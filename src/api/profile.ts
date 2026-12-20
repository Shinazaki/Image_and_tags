import {apiClient} from "./client.ts";
import {CurrentUser} from "./auth.ts";

export interface updateProfilePayload {
  name: string;
  surname: string;
}

export const getCurrentUser = async (): Promise<CurrentUser> => {
  const response = await apiClient.get<CurrentUser>("/profile");
  return response.data;
};

export const updateUserInfo = async (data: updateProfilePayload): Promise<CurrentUser> => {
  const response = await apiClient.patch<CurrentUser>("/profile", data);
  return response.data;
};