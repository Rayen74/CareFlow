/**
 * Authentication context provider managing user session, restoration, and logout.
 *
 * Exports:
 * - AuthStatus
 * - AuthContextValue
 * - AuthProvider
 * - useAuth
 */

"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { useRouter } from "next/navigation";
import { login as apiLogin } from "@/lib/api/auth";
import { setUnauthorizedHandler } from "@/lib/api/client";
import { getMe } from "@/lib/api/users";
import { getDefaultRouteForRole, ROUTES } from "@/lib/auth/permissions";
import { clearToken, getToken, setToken } from "@/lib/auth/session";
import type { User } from "@/types/api";

export type AuthStatus = "loading" | "authenticated" | "unauthenticated";

export interface AuthContextValue {
  user: User | null;
  status: AuthStatus;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

/**
 * Provide authentication state and actions to the application tree.
 * @param props Children to render inside the provider.
 * @returns AuthContext.Provider wrapping children.
 */
export function AuthProvider({ children }: { children: ReactNode }) {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [status, setStatus] = useState<AuthStatus>("loading");

  const logout = useCallback(() => {
    clearToken();
    setUser(null);
    setStatus("unauthenticated");
    router.replace(ROUTES.LOGIN);
  }, [router]);

  useEffect(() => {
    setUnauthorizedHandler(logout);
    return () => setUnauthorizedHandler(null);
  }, [logout]);

  useEffect(() => {
    let cancelled = false;
    const token = getToken();
    if (!token) {
      Promise.resolve().then(() => {
        if (!cancelled) {
          setStatus("unauthenticated");
        }
      });
      return () => {
        cancelled = true;
      };
    }
    getMe()
      .then((me) => {
        if (!cancelled) {
          setUser(me);
          setStatus("authenticated");
        }
      })
      .catch(() => {
        if (!cancelled) {
          clearToken();
          setUser(null);
          setStatus("unauthenticated");
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(
    async (email: string, password: string) => {
      const tokenRes = await apiLogin(email, password);
      setToken(tokenRes.access_token);
      const me = await getMe();
      setUser(me);
      setStatus("authenticated");
      window.location.assign(getDefaultRouteForRole(me.role));
    },
    []
  );

  return (
    <AuthContext.Provider value={{ user, status, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

/**
 * Access the current authentication context.
 * @returns AuthContextValue with user, status, login, and logout.
 * @throws {Error} If called outside of AuthProvider.
 */
export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
