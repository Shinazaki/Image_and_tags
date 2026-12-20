import {isAxiosError} from "axios";
import {apiClient} from "./client";
import {getRequestErrorMessage} from "./errors";

export interface User {
  id: number;
  username: string;
  firstName: string;
  lastName: string;
  role: string;
}

export interface CurrentUser {
  id: number;
  username: string;
  name: string;
  surname: string;
  email: string;
  role: string;
  avatar_url?: string | null;
}

export interface LoginPayload {
  username: string;
  password: string;
}

export interface RegisterPayload {
  username: string;
  email: string;
  name: string;
  surname: string;
  password: string;
}

export const registerUser = async (data: RegisterPayload): Promise<User> => {
  const response = await apiClient.post<User>("/auth/register", data);
  return response.data;
};

export const resendVerificationEmail = async (email: string): Promise<{message: string}> => {
  const response = await apiClient.post<{message: string}>("/auth/resend-verification", {
    email,
  });
  return response.data;
};

export const loginUser = async (data: LoginPayload): Promise<User> => {
  const response = await apiClient.post<User>("/auth/login", data);
  return response.data;
};

export const logoutUser = async (): Promise<User> => {
  const response = await apiClient.post<User>("/auth/logout");
  return response.data;
};

export interface ChangePasswordPayload {
  oldPassword: string;
  newPassword: string;
}

export const changePassword = async (data: ChangePasswordPayload): Promise<any> => {
  const mappedData = {
    old_password: data.oldPassword,
    new_password: data.newPassword,
  }
  const response = await apiClient.patch<any>("/auth/change-password", mappedData);
  return response.data;
};

export const getAuthErrorMessage = (error: unknown): string =>
  isAxiosError(error) && error.response?.status === 401
    ? "Неверное имя или пароль"
    : getRequestErrorMessage(error);
