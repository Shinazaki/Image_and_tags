import axios from "axios";
import { useCallback, useEffect, useRef, useState } from "react";
import { getRequestErrorMessage } from "../api/errors";
import { getPostById, type Post } from "../api/posts";

export const usePost = (id: number) => {
  const [post, setPost] = useState<Post | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isNotFound, setIsNotFound] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const requestIdRef = useRef(0);

  const loadPost = useCallback(async () => {
    const requestId = ++requestIdRef.current;

    if (!Number.isInteger(id) || id <= 0) {
      setPost(null);
      setError(null);
      setIsNotFound(true);
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setIsNotFound(false);
    setError(null);
    setPost(null);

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

      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setIsNotFound(true);
      } else {
        setError(getRequestErrorMessage(err));
      }
    } finally {
      if (requestId === requestIdRef.current) {
        setIsLoading(false);
      }
    }
  }, [id]);

  useEffect(() => {
    void loadPost();

    return () => {
      requestIdRef.current += 1;
    };
  }, [loadPost]);

  const retry = useCallback(() => {
    void loadPost();
  }, [loadPost]);

  return {
    post,
    isLoading,
    isNotFound,
    error,
    retry,
  };
};
