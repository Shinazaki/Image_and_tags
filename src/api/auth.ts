import axios from "axios";
import { apiClient } from "./client";

export interface RegisterPayload {
  username: string;
  email: string;
  name: string;
  surname: string;
  password: string;
}

export interface LoginPayload {
  username: string;
  password: string;
}

export interface AuthResponse {
  message: string;
}

export const registerUser = async (
  data: RegisterPayload,
): Promise<AuthResponse> => {
  const response = await apiClient.post<AuthResponse>("/auth/register", data);
  return response.data;
};

export const loginUser = async (data: LoginPayload): Promise<AuthResponse> => {
  const response = await apiClient.post<AuthResponse>("/auth/login", data);
  return response.data;
};

export const logoutUser = async (): Promise<AuthResponse> => {
  const response = await apiClient.post<AuthResponse>("/auth/logout");
  return response.data;
};

interface ValidationError {
  msg?: string;
}

export const getAuthErrorMessage = (error: unknown): string => {
  if (axios.isAxiosError(error)) {
    if (!error.response) {
      return "Не удалось подключиться к серверу";
    }

    if (error.response.status == 401) {
      return "Неверное имя или пароль";
    }

    const detail: unknown = error.response.data?.detail;

    if (typeof detail === "string") {
      return detail;
    }

    if (Array.isArray(detail)) {
      const messages = detail
        .map((item: ValidationError | null) => item?.msg)
        .filter((message): message is string => Boolean(message));

      if (messages.length > 0) {
        return messages.join("; ");
      }
    }

    return `Ошибка запроса (${error.response.status})`;
  }

  return error instanceof Error ? error.message : "Неизвестная ошибка";
};
