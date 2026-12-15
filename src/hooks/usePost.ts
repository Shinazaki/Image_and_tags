import { useCallback, useEffect, useRef, useState } from "react";
import { getPostById, type Post } from "../api/posts";

export const usePost = (id: number) => {
  const [post, setPost] = useState<Post | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const isLoadingRef = useRef(false);
  const requestIdRef = useRef(0);

  const loadPost = useCallback(async () => {
    if (isLoadingRef.current) {
      return;
    }

    isLoadingRef.current = true;
    setIsLoading(true);
    setError(null);

    const requestId = ++requestIdRef.current;

    try {
      const data = await getPostById(id);

      if (requestId !== requestIdRef.current) {
        return;
      }

      setPost(data);
    } catch (err) {
      if (requestId !== requestIdRef.current) {
        return;
      }
    } finally {
      if (requestId === requestIdRef.current) {
        isLoadingRef.current = false;
        setIsLoading(false);
      }
    }
  }, [id]);

  useEffect(() => {
    void loadPost();

    return () => {
      requestIdRef.current += 1;
      isLoadingRef.current = false;
    };
  }, [loadPost]);

  const retry = useCallback(() => {
    void loadPost();
  }, [loadPost]);

  return {
    post,
    isLoading,
    error,
    retry,
  };
};
