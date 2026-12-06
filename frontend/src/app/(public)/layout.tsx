/**
 * Shared layout for public authentication routes (`/login` and `/register`).
 *
 * Exports:
 * - PublicAuthLayout (default)
 */

import type { ReactNode } from "react";
import { AuthShell } from "@/features/auth/components/AuthShell";

/**
 * Wrap public auth pages in the split-screen AuthShell.
 * @param props Layout children.
 * @returns AuthShell wrapping children.
 */
export default function PublicAuthLayout({
  children,
}: {
  children: ReactNode;
}) {
  return <AuthShell>{children}</AuthShell>;
}
