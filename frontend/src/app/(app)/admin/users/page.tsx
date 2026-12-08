/**
 * Admin user management page composing AdminUsersView.
 *
 * Exports:
 * - AdminUsersPage (default)
 */

import { AdminUsersView } from "@/features/users/components/AdminUsersView";

/**
 * Render the `/admin/users` page.
 */
export default function AdminUsersPage() {
  return <AdminUsersView />;
}
