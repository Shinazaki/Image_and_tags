import axios, { type AxiosError, type InternalAxiosRequestConfig } from "axios";
import { clearStoredUser } from "../auth/session";

const baseURL = import.meta.env.VITE_API_URL?.trim() || "";

export const apiClient = axios.create({
  baseURL,
  withCredentials: true,
});

type RetriableConfig = InternalAxiosRequestConfig & { _retry?: boolean };

const SKIP_REFRESH = [
  "/auth/login",
  "/auth/register",
  "/auth/refresh",
  "/auth/logout",
];

const isSkipRefresh = (url = "") =>
  SKIP_REFRESH.some((path) => url === path || url.startsWith(`${path}?`));

let refreshPromise: Promise<void> | null = null;

const refreshSession = () => {
  refreshPromise ??= apiClient
    .post("/auth/refresh")
    .then(() => undefined)
    .finally(() => {
      refreshPromise = null;
    });

  return refreshPromise;
};

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const config = error.config as RetriableConfig | undefined;

    if (
      error.response?.status !== 401 ||
      !config ||
      config._retry ||
      isSkipRefresh(config.url)
    ) {
      return Promise.reject(error);
    }

    config._retry = true;

    try {
      await refreshSession();
    } catch (refreshError) {
      if (
        axios.isAxiosError(refreshError) &&
        refreshError.response?.status === 401
      ) {
        clearStoredUser();
        window.location.assign("/login");
      }
      return Promise.reject(error);
    }

    return apiClient.request(config);
  },
);
