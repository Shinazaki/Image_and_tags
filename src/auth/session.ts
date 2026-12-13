export interface AuthUser {
  username: string;
}

const STORAGE_KEY = "user";

export const clearStoredUser = (): void => {
  localStorage.removeItem(STORAGE_KEY);
};

export const readStoredUser = (): AuthUser | null => {
  try {
    const rawUser = localStorage.getItem(STORAGE_KEY);
    if (!rawUser) {
      return null;
    }

    const parsedUser: unknown = JSON.parse(rawUser);
    if (
      typeof parsedUser === "object" &&
      parsedUser !== null &&
      "username" in parsedUser &&
      typeof parsedUser.username === "string"
    ) {
      return { username: parsedUser.username };
    }
  } catch {
    clearStoredUser();
  }

  return null;
};

export const storeUser = (username: string): AuthUser => {
  const user: AuthUser = { username };
  localStorage.setItem(STORAGE_KEY, JSON.stringify(user));
  return user;
};
