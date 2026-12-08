/**
 * Authenticated application shell with role-based navigation, header, and route guard.
 *
 * Note: Client-side route guarding is a UX convenience only; the backend
 * enforces real authorization on every API endpoint.
 *
 * Exports:
 * - AppShell, AppShellProps
 */

"use client";

import { useEffect, type ReactNode } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Logo } from "@/components/brand/Logo";
import { Alert } from "@/components/ui/Alert";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Spinner } from "@/components/ui/Spinner";
import {
  getAllowedNavItems,
  isRouteAllowed,
  ROUTES,
} from "@/lib/auth/permissions";
import { useAuth } from "@/providers/AuthProvider";
import { ROLE_LABELS } from "@/types/api";

export interface AppShellProps {
  children: ReactNode;
}

/**
 * Render the authenticated layout shell, guarding routes by auth status and role.
 * @param props AppShellProps containing the page content.
 * @returns Protected app shell, loading spinner, or access denied state.
 */
export function AppShell({ children }: AppShellProps) {
  const { user, status, logout } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  useEffect(() => {
    if (status === "unauthenticated") {
      router.replace(ROUTES.LOGIN);
    }
  }, [status, router]);

  if (status === "loading" || status === "unauthenticated" || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-slate-500">
        <Spinner size="lg" label="Loading session" />
      </div>
    );
  }

  const navItems = getAllowedNavItems(user.role);
  const allowed = isRouteAllowed(pathname, user.role);

  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
          <div className="flex items-center gap-6">
            <Logo variant="dark" size="sm" />
            <nav aria-label="Main navigation" className="hidden gap-1 sm:flex">
              {navItems.map((item) => {
                const active =
                  pathname === item.href ||
                  pathname.startsWith(`${item.href}/`);
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                      active
                        ? "bg-brand-50 text-brand-700"
                        : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                    }`}
                  >
                    {item.label}
                  </Link>
                );
              })}
            </nav>
          </div>

          <div className="flex items-center gap-3">
            <div className="hidden items-center gap-2 sm:flex">
              <span className="text-sm font-medium text-slate-700">
                {user.full_name}
              </span>
              <Badge variant="info">{ROLE_LABELS[user.role]}</Badge>
            </div>
            <Button variant="secondary" size="sm" onClick={logout}>
              Log out
            </Button>
          </div>
        </div>

        {/* Mobile navigation bar */}
        <nav
          aria-label="Mobile navigation"
          className="flex gap-1 overflow-x-auto border-t border-slate-100 px-4 py-2 sm:hidden"
        >
          {navItems.map((item) => {
            const active =
              pathname === item.href || pathname.startsWith(`${item.href}/`);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`whitespace-nowrap rounded-md px-3 py-1.5 text-xs font-medium ${
                  active
                    ? "bg-brand-50 text-brand-700"
                    : "text-slate-600 hover:bg-slate-100"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>
      </header>

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6">
        {allowed ? (
          children
        ) : (
          <Alert variant="error" title="Access denied">
            You do not have permission to view this page.
          </Alert>
        )}
      </main>
    </div>
  );
}
