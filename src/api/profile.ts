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

export const uploadAvatar = async (file: File): Promise<CurrentUser> => {
  const formData = new FormData();
  formData.append("avatar", file);

  const response = await apiClient.patch<CurrentUser>(
    "/profile/avatar",
    formData,
  );

  return response.data;
};

export const deleteAvatar = async (): Promise<CurrentUser> => {

  const response = await apiClient.delete<CurrentUser>(
    "/profile/avatar",
  );

  return response.data;
};

export const deleteUserByAdmin = async (userId: number): Promise<void> => {
  await apiClient.delete(`/admin/users/${userId}`);
};