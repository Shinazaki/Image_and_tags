import axios from "axios";
import { useCallback, useEffect, useRef, useState } from "react";
import { getRequestErrorMessage } from "../api/errors";
import {
  getUserPosts,
  type Post,
  type PostAuthor,
  type PostsSort,
} from "../api/posts";

const PAGE_SIZE = 24;
const EMPTY_POSTS: Post[] = [];

interface UserPostsState {
  key: string;
  profile: PostAuthor | null;
  posts: Post[];
  total: number;
  page: number;
}

const getKey = (username: string, sort: PostsSort) => `${username}\u0000${sort}`;

export const useUserPosts = (username: string, sort: PostsSort = "new") => {
  const key = getKey(username, sort);

  const [state, setState] = useState<UserPostsState>(() => ({
    key,
    profile: null,
    posts: [],
    total: 0,
    page: 0,
  }));
  const [isLoading, setIsLoading] = useState(true);
  const [isNotFound, setIsNotFound] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const requestSeqRef = useRef(0);
  const abortRef = useRef<AbortController | null>(null);
  const loadingRef = useRef(false);

  const requestPage = useCallback(
    async (
      targetPage: number,
      replace: boolean,
      targetUsername: string,
      targetSort: PostsSort,
      targetKey: string,
    ) => {
      abortRef.current?.abort();

      if (!targetUsername.trim()) {
        setState({ key: targetKey, profile: null, posts: [], total: 0, page: 0 });
        setIsNotFound(true);
        setError(null);
        setIsLoading(false);
        return;
      }

      const controller = new AbortController();
      abortRef.current = controller;
      const seq = ++requestSeqRef.current;

      loadingRef.current = true;
      setIsLoading(true);
      setIsNotFound(false);
      setError(null);

      if (replace) {
        setState({
          key: targetKey,
          profile: null,
          posts: [],
          total: 0,
          page: 0,
        });
      }

      try {
        const data = await getUserPosts({
          username: targetUsername,
          page: targetPage,
          limit: PAGE_SIZE,
          sort: targetSort,
          signal: controller.signal,
        });

        if (controller.signal.aborted || seq !== requestSeqRef.current) {
          return;
        }

        setState((prev) => {
          if (prev.key !== targetKey) {
            return prev;
          }

          if (replace) {
            return {
              key: targetKey,
              profile: data.user,
              posts: data.items,
              total: data.total,
              page: targetPage,
            };
          }

          const existingIds = new Set(prev.posts.map((post) => post.id));
          const newItems = data.items.filter((post) => !existingIds.has(post.id));

          return {
            key: targetKey,
            profile: data.user,
            posts: [...prev.posts, ...newItems],
            total: data.total,
            page: targetPage,
          };
        });
      } catch (err) {
        if (controller.signal.aborted || seq !== requestSeqRef.current) {
          return;
        }

        if (axios.isAxiosError(err) && err.response?.status === 404) {
          setIsNotFound(true);
        } else {
          setError(getRequestErrorMessage(err));
        }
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
    void requestPage(1, true, username, sort, key);

    return () => {
      requestSeqRef.current += 1;
      abortRef.current?.abort();
      abortRef.current = null;
      loadingRef.current = false;
    };
  }, [key, username, sort, requestPage]);

  const isCurrent = state.key === key;
  const profile = isCurrent ? state.profile : null;
  const posts = isCurrent ? state.posts : EMPTY_POSTS;
  const total = isCurrent ? state.total : 0;
  const page = isCurrent ? state.page : 0;
  const hasMore = isCurrent && posts.length < total;

  const loadMore = useCallback(() => {
    if (loadingRef.current || !isCurrent || posts.length >= total) {
      return;
    }

    void requestPage(page + 1, false, username, sort, key);
  }, [isCurrent, key, page, posts.length, requestPage, sort, total, username]);

  const retry = useCallback(() => {
    if (loadingRef.current) {
      return;
    }

    const targetPage = page === 0 ? 1 : page + 1;
    void requestPage(targetPage, page === 0, username, sort, key);
  }, [key, page, requestPage, sort, username]);

  return {
    profile,
    posts,
    total,
    isLoading: !isCurrent || isLoading,
    isNotFound: isCurrent && isNotFound,
    error: isCurrent ? error : null,
    hasMore,
    loadMore,
    retry,
  };
};
