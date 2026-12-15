export interface AuthUser {
  username: string;
}

const STORAGE_KEY = "user";

export const clearStoredUser = (): void => {
  localStorage.removeItem(STORAGE_KEY);
};

export const readStoredUser = (): AuthUser | null => {
  try {
    const user = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? "null");

    return typeof user?.username === "string"
      ? { username: user.username }
      : null;
  } catch {
    clearStoredUser();
    return null;
  }
};

export const storeUser = (username: string): AuthUser => {
  const user = { username };
  localStorage.setItem(STORAGE_KEY, JSON.stringify(user));
  return user;
};
