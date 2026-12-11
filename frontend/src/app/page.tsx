/**
 * Root page: redirects visitors directly to the login page.
 *
 * Exports:
 * - HomePage (default)
 */

import { redirect } from "next/navigation";
import { ROUTES } from "@/lib/auth/permissions";

export const instant = false;

/**
 * Redirect root `/` to `/login`.
 */
export default function HomePage() {
  redirect(ROUTES.LOGIN);
}
