import {apiClient} from "./client";

export interface Tag {
  id: number;
  name: string;
  usage_count: number;
  is_banned: boolean;
}

export interface PostAuthor {
  id: number;
  username: string;
  name: string;
  surname: string;
  avatar_url?: string | null;
}

export interface Post {
  id: number;
  name: string;
  description: string | null;
  image_url: string;
  created_at: string;
  author: PostAuthor;
  likes_count: number;
  is_liked?: boolean;
  tags: Tag[];
}

export interface CreatePostPayload {
  name: string;
  description?: string;
  tags: string[];
  image: File;
}

export type PostsSort = "new" | "old" | "likes";

export interface GetPostsParams {
  page?: number;
  limit?: number;
  q?: string;
  sort?: PostsSort;
  signal?: AbortSignal;
}

export interface PaginatedPosts {
  items: Post[];
  total: number;
}

export interface LikePost {
  postId: number;
  liked: boolean;
  likesCount: number;
}

interface LikePostResponse {
  post_id: number;
  liked: boolean;
  likes_count: number;
}

export interface UserPostsResponse {
  user: PostAuthor;
  items: Post[];
  total: number;
}

export interface GetUserPostsParams {
  username: string;
  page?: number;
  limit?: number;
  sort?: PostsSort;
  signal?: AbortSignal;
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

export const changeLikePost = async (id: number): Promise<LikePost> => {
  const response = await apiClient.post<LikePostResponse>(`/posts/${id}/like`);

  return {
    postId: response.data.post_id,
    liked: response.data.liked,
    likesCount: response.data.likes_count,
  };
};

export const getPosts = async ({
                                 page = 1,
                                 limit = 9,
                                 q,
                                 sort,
                                 signal,
                               }: GetPostsParams): Promise<PaginatedPosts> => {
  const response = await apiClient.get<PaginatedPosts>("/posts", {
    params: {
      page,
      limit,
      ...(q ? {q} : {}),
      ...(sort ? {sort} : {}),
    },
    signal,
  });
  return response.data;
};

export const getRandomPosts = async ({
                                       limit = 9,
                                       signal,
                                     }: GetPostsParams): Promise<Post[]> => {
  const response = await apiClient.get<Post[]>("/posts/random", {
    params: {
      limit,
    },
    signal,
  });
  return response.data;
};

export const getPostById = async (id: number): Promise<Post> => {
  const response = await apiClient.get<Post>(`/posts/${id}`);
  return response.data;
};

export const getUserPosts = async ({
                                     username,
                                     page = 1,
                                     limit = 24,
                                     sort,
                                     signal,
                                   }: GetUserPostsParams): Promise<UserPostsResponse> => {
  const response = await apiClient.get<UserPostsResponse>(
    `/posts/user/${encodeURIComponent(username)}`,
    {
      params: {
        page,
        limit,
        ...(sort ? {sort} : {}),
      },
      signal,
    },
  );
  return response.data;
};

export const deletePost = async (id: number): Promise<void> => {
  await apiClient.delete(`/posts/${id}`);
};
