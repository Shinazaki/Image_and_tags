import { apiClient } from "./client";

export interface Tag {
  id: number;
  name: string;
  usage_count: number;
  is_banned: boolean;
}

export interface PostAuthor {
  id: number;
  username: string;
}

export interface Post {
  id: number;
  name: string;
  description: string | null;
  image_url: string;
  created_at: string;
  author: PostAuthor;
  tags: Tag[];
}

export interface CreatePostPayload {
  name: string;
  description?: string;
  tags: string[];
  image: File;
}

export const createPost = async (data: CreatePostPayload): Promise<Post> => {
  const formData = new FormData();
  formData.append("name", data.name);

  if (data.description) {
    formData.append("description", data.description);
  }

  data.tags.forEach((tag) => formData.append("tags", tag));
  formData.append("image", data.image);

  const response = await apiClient.post<Post>("/posts", formData);
  return response.data;
};
