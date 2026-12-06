/**
 * Split-screen authentication shell combining BrandPanel and a centered form slot.
 *
 * Exports:
 * - AuthShell, AuthShellProps
 */

import type { ReactNode } from "react";
import { BrandPanel } from "@/features/auth/components/BrandPanel";

export interface AuthShellProps {
  children: ReactNode;
}

/**
 * Render the responsive split-screen layout for login and registration pages.
 * @param props AuthShellProps containing the form card content.
 * @returns Full-height split-screen container.
 */
export function AuthShell({ children }: AuthShellProps) {
  return (
    <div className="flex min-h-screen flex-col lg:flex-row">
      <BrandPanel />
      <main className="flex flex-1 items-center justify-center bg-slate-50 px-4 py-8 sm:px-6 lg:px-12">
        <div className="animate-fade-slide-in w-full max-w-md">{children}</div>
      </main>
    </div>
  );
}
