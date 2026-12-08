/**
 * Read-only user profile page displaying data from the authenticated session.
 *
 * Exports:
 * - ProfilePage (default)
 */

"use client";

import { Badge } from "@/components/ui/Badge";
import { useAuth } from "@/providers/AuthProvider";
import { ROLE_LABELS } from "@/types/api";

/**
 * Render the current user's profile information in read-only mode.
 * @returns Profile view.
 */
export default function ProfilePage() {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Profile</h1>
        <p className="mt-1 text-sm text-slate-600">
          Your account details (read-only).
        </p>
      </div>

      <dl className="divide-y divide-slate-200 rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="grid grid-cols-3 gap-4 px-6 py-4">
          <dt className="text-sm font-medium text-slate-500">Full name</dt>
          <dd className="col-span-2 text-sm text-slate-900">{user.full_name}</dd>
        </div>
        <div className="grid grid-cols-3 gap-4 px-6 py-4">
          <dt className="text-sm font-medium text-slate-500">Email</dt>
          <dd className="col-span-2 text-sm text-slate-900">{user.email}</dd>
        </div>
        <div className="grid grid-cols-3 gap-4 px-6 py-4">
          <dt className="text-sm font-medium text-slate-500">Role</dt>
          <dd className="col-span-2">
            <Badge variant="info">{ROLE_LABELS[user.role]}</Badge>
          </dd>
        </div>
        <div className="grid grid-cols-3 gap-4 px-6 py-4">
          <dt className="text-sm font-medium text-slate-500">Status</dt>
          <dd className="col-span-2">
            <Badge variant={user.is_active ? "success" : "danger"}>
              {user.is_active ? "Active" : "Inactive"}
            </Badge>
          </dd>
        </div>
        <div className="grid grid-cols-3 gap-4 px-6 py-4">
          <dt className="text-sm font-medium text-slate-500">Created</dt>
          <dd className="col-span-2 text-sm text-slate-900">
            {new Date(user.created_at).toLocaleDateString()}
          </dd>
        </div>
      </dl>
    </div>
  );
}
