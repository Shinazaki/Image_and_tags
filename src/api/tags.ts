import { apiClient } from "./client";

export interface TagBanPayload {
  is_banned: boolean;
}

export const setTagBan = async (
  tagId: number,
  isBanned: boolean,
): Promise<void> => {
  const payload: TagBanPayload = { is_banned: isBanned };
  await apiClient.patch(`/admin/tags/${tagId}/ban`, payload);
};
