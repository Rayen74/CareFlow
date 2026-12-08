/**
 * Shared layout for authenticated application routes.
 *
 * Exports:
 * - AppLayout (default)
 */

import type { ReactNode } from "react";
import { AppShell } from "@/components/layout/AppShell";

/**
 * Wrap protected pages in the AppShell.
 * @param props Layout children.
 * @returns AppShell wrapping children.
 */
export default function AppLayout({ children }: { children: ReactNode }) {
  return <AppShell>{children}</AppShell>;
}
