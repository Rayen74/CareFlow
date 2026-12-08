/**
 * Authenticated dashboard landing page.
 *
 * Exports:
 * - DashboardPage (default)
 */

"use client";

import { Badge } from "@/components/ui/Badge";
import { useAuth } from "@/providers/AuthProvider";
import { ROLE_LABELS } from "@/types/api";

/**
 * Render a simple welcome dashboard showing the current user's name and role.
 * @returns Dashboard view.
 */
export default function DashboardPage() {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <div className="space-y-6">
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              Welcome, {user.full_name}
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              You are signed in to the FlowCare clinic platform.
            </p>
          </div>
          <Badge variant="info">{ROLE_LABELS[user.role]}</Badge>
        </div>
      </section>
    </div>
  );
}
