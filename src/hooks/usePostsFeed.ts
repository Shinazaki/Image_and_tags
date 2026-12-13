import { useCallback, useEffect, useRef, useState } from "react";
import { getRequestErrorMessage } from "../api/errors";
import { getPosts, type Post } from "../api/posts";

const PAGE_SIZE = 24;

export const usePostsFeed = () => {
  const [posts, setPosts] = useState<Post[]>([]);
  const [page, setPage] = useState(0);
  const [pages, setPages] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const isLoadingRef = useRef(false);

  const loadPage = useCallback(async (nextPage: number) => {
    if (isLoadingRef.current) {
      return;
    }

    isLoadingRef.current = true;
    setIsLoading(true);
    setError(null);

    try {
      const data = await getPosts({ page: nextPage, limit: PAGE_SIZE });

      setPosts((prev) => {
        if (nextPage === 1) {
          return data.items;
        }

        const existingIds = new Set(prev.map((post) => post.id));

        return [
          ...prev,
          ...data.items.filter((post) => !existingIds.has(post.id)),
        ];
      });

      setPage(data.page);
      setPages(data.pages);
    } catch (err) {
      setError(getRequestErrorMessage(err));
    } finally {
      isLoadingRef.current = false;
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadPage(1);
  }, [loadPage]);

  const hasMore = page < pages;

  const loadMore = useCallback(() => {
    if (!hasMore) {
      return;
    }

    void loadPage(page + 1);
  }, [hasMore, page, loadPage]);

  const retry = useCallback(() => {
    void loadPage(page === 0 ? 1 : page + 1);
  }, [page, loadPage]);

  return {
    posts,
    isLoading,
    error,
    hasMore,
    loadMore,
    retry,
  };
};
