import { createContext, useContext, useState, type ReactNode } from "react";
import { logoutUser } from "../api/auth";
import {
  clearStoredUser,
  readStoredUser,
  storeUser,
  type AuthUser,
} from "./session";

interface AuthContextValue {
  user: AuthUser | null;
  signIn: (username: string) => void;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<AuthUser | null>(readStoredUser);

  const signIn = (username: string) => {
    setUser(storeUser(username));
  };

  const signOut = async () => {
    clearStoredUser();
    setUser(null);

    try {
      await logoutUser();
    } catch {}
  };

  return (
    <AuthContext.Provider value={{ user, signIn, signOut }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextValue => {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }

  return context;
};
