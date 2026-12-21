import { useCallback, useEffect, useRef, useState } from "react";
import { getRequestErrorMessage } from "../api/errors";
import { getPosts, type Post, type PostsSort } from "../api/posts";
import { clearScrollPositions } from "../utils/scrollMemory";

const PAGE_SIZE = 24;
const EMPTY_POSTS: Post[] = [];

export interface UsePostsFeedParams {
  query?: string;
  sort?: PostsSort;
}

interface FeedCriteria {
  key: string;
  query: string;
  sort: PostsSort;
}

interface FeedState {
  key: string;
  posts: Post[];
  total: number;
  page: number;
}

const getFeedKey = (query: string, sort: PostsSort) => `${sort}\u0000${query}`;

const feedCache = new Map<string, FeedState>();

export const invalidatePostsFeedCache = () => {
  feedCache.clear();
  clearScrollPositions();
};

export const usePostsFeed = ({
  query = "",
  sort = "new",
}: UsePostsFeedParams = {}) => {
  const key = getFeedKey(query, sort);
  const cachedFeed = feedCache.get(key);

  const [feed, setFeed] = useState<FeedState>(() => cachedFeed ?? {
    key,
    posts: [],
    total: 0,
    page: 0,
  });
  const [isLoading, setIsLoading] = useState(!cachedFeed);
  const [error, setError] = useState<string | null>(null);

  const requestSeqRef = useRef(0);
  const abortRef = useRef<AbortController | null>(null);
  const loadingRef = useRef(false);

  const requestPage = useCallback(
    async (targetPage: number, replace: boolean, criteria: FeedCriteria) => {
      abortRef.current?.abort();

      const controller = new AbortController();
      abortRef.current = controller;
      const seq = ++requestSeqRef.current;

      loadingRef.current = true;
      setIsLoading(true);
      setError(null);

      if (replace) {
        setFeed({
          key: criteria.key,
          posts: [],
          total: 0,
          page: 0,
        });
      }

      try {
        const data = await getPosts({
          page: targetPage,
          limit: PAGE_SIZE,
          q: criteria.query || undefined,
          sort: criteria.sort,
          signal: controller.signal,
        });

        if (controller.signal.aborted || seq !== requestSeqRef.current) {
          return;
        }

        setFeed((prev) => {
          if (prev.key !== criteria.key) {
            return prev;
          }

          if (replace) {
            return {
              key: criteria.key,
              posts: data.items,
              total: data.total,
              page: targetPage,
            };
          }

          const existingIds = new Set(prev.posts.map((post) => post.id));
          const newItems = data.items.filter(
            (post) => !existingIds.has(post.id),
          );

          return {
            key: criteria.key,
            posts: [...prev.posts, ...newItems],
            total: data.total,
            page: targetPage,
          };
        });
      } catch (err) {
        if (controller.signal.aborted || seq !== requestSeqRef.current) {
          return;
        }

        setError(getRequestErrorMessage(err));
      } finally {
        if (seq === requestSeqRef.current) {
          loadingRef.current = false;
          setIsLoading(false);
        }
      }
    },
    [],
  );

  useEffect(() => {
    const cached = feedCache.get(key);

    if (cached) {
      requestSeqRef.current += 1;
      abortRef.current?.abort();
      abortRef.current = null;
      loadingRef.current = false;
      setFeed(cached);
      setIsLoading(false);
      setError(null);
    } else {
      void requestPage(1, true, { key, query, sort });
    }

    return () => {
      requestSeqRef.current += 1;
      abortRef.current?.abort();
      abortRef.current = null;
      loadingRef.current = false;
    };
  }, [key, query, sort, requestPage]);

  useEffect(() => {
    if (feed.key === key && feed.posts.length > 0) {
      feedCache.set(feed.key, feed);
    }
  }, [feed, key]);

  const isCurrent = feed.key === key;
  const posts = isCurrent ? feed.posts : EMPTY_POSTS;
  const total = isCurrent ? feed.total : 0;
  const page = isCurrent ? feed.page : 0;
  const hasMore = isCurrent && posts.length < total;

  const loadMore = useCallback(() => {
    if (loadingRef.current || !isCurrent || posts.length >= total) {
      return;
    }

    void requestPage(page + 1, false, { key, query, sort });
  }, [isCurrent, key, page, posts.length, query, requestPage, sort, total]);

  const retry = useCallback(() => {
    if (loadingRef.current) {
      return;
    }

    const targetPage = page === 0 ? 1 : page + 1;
    void requestPage(targetPage, page === 0, { key, query, sort });
  }, [key, page, query, requestPage, sort]);

  return {
    posts,
    total,
    isLoading: !isCurrent || isLoading,
    error: isCurrent ? error : null,
    hasMore,
    loadMore,
    retry,
  };
};
