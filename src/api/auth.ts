import axios from "axios";
import { apiClient } from "./client";
import { getRequestErrorMessage } from "./errors";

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

export const getAuthErrorMessage = (error: unknown): string => {
  if (axios.isAxiosError(error) && error.response?.status === 401) {
    return "Неверное имя или пароль";
  }

  return getRequestErrorMessage(error);
};
