"use client";

import React, { createContext, useContext, useState, useEffect, ReactNode } from "react";
import { fetchApi, setToken, clearToken, getToken, ApiError } from "@/lib/api";

type User = {
  id: string;
  email: string;
  name?: string | null;
};

type AuthContextType = {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, name?: string) => Promise<void>;
  logout: () => void;
};

/** Backend response shape for /auth/login and /auth/register */
interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Restore session from localStorage on mount
  useEffect(() => {
    const token = getToken();
    if (token) {
      // Validate the token by hitting a protected endpoint
      fetchApi<User[]>("/api/history")
        .then(() => {
          // Token is valid — decode user info from stored data
          const storedUser = localStorage.getItem("classipaws_user");
          if (storedUser) {
            setUser(JSON.parse(storedUser));
          }
        })
        .catch(() => {
          // Token expired or invalid — clear it
          clearToken();
          localStorage.removeItem("classipaws_user");
        })
        .finally(() => setIsLoading(false));
    } else {
      setIsLoading(false);
    }
  }, []);

  const login = async (email: string, password: string): Promise<void> => {
    const data = await fetchApi<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    setToken(data.access_token);
    localStorage.setItem("classipaws_user", JSON.stringify(data.user));
    setUser(data.user);
  };

  const register = async (email: string, password: string, name?: string): Promise<void> => {
    const data = await fetchApi<TokenResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, name: name || null }),
    });
    setToken(data.access_token);
    localStorage.setItem("classipaws_user", JSON.stringify(data.user));
    setUser(data.user);
  };

  const logout = () => {
    clearToken();
    localStorage.removeItem("classipaws_user");
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{ user, isAuthenticated: !!user, isLoading, login, register, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
