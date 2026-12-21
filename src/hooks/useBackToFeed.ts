import { useCallback } from "react";
import { useNavigate } from "react-router-dom";

const getHistoryIndex = (): number | null => {
  const state = window.history.state as { idx?: unknown } | null;
  return typeof state?.idx === "number" ? state.idx : null;
};

let lastFeedIndex: number | null = null;

export const rememberFeedHistoryEntry = () => {
  lastFeedIndex = getHistoryIndex();
};

export const useBackToFeed = () => {
  const navigate = useNavigate();

  return useCallback(() => {
    const currentIndex = getHistoryIndex();

    if (
      lastFeedIndex !== null &&
      currentIndex !== null &&
      currentIndex > lastFeedIndex
    ) {
      navigate(-(currentIndex - lastFeedIndex));
      return;
    }

    navigate("/");
  }, [navigate]);
};
