import axios, {
  type AxiosError,
  type InternalAxiosRequestConfig,
} from "axios";
import { clearStoredUser } from "../auth/session";

const baseURL = import.meta.env.VITE_API_URL?.trim() || "";

export const apiClient = axios.create({
  baseURL,
  withCredentials: true,
});

const SKIP_REFRESH = new Set([
  "/auth/login",
  "/auth/register",
  "/auth/refresh",
  "/auth/logout",
]);

type RetriableConfig = InternalAxiosRequestConfig & { _retry?: boolean };

let refreshPromise: Promise<void> | null = null;

const refreshSession = (): Promise<void> => {
  if (!refreshPromise) {
    refreshPromise = axios
      .post(`${baseURL}/auth/refresh`, undefined, { withCredentials: true })
      .then(() => undefined)
      .finally(() => {
        refreshPromise = null;
      });
  }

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
      SKIP_REFRESH.has(config.url ?? "")
    ) {
      return Promise.reject(error);
    }

    config._retry = true;

    try {
      await refreshSession();
    } catch (refreshError) {
      if (axios.isAxiosError(refreshError) && refreshError.response?.status === 401) {
        clearStoredUser();
        window.location.assign("/login");
      }

      return Promise.reject(error);
    }

    return apiClient.request(config);
  },
);
