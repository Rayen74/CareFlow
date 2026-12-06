/**
 * Accessible alert banner primitive for feedback and error messages.
 *
 * Exports:
 * - Alert, AlertProps, AlertVariant
 */

import type { ReactNode } from "react";

export type AlertVariant = "error" | "success" | "info" | "warning";

export interface AlertProps {
  variant?: AlertVariant;
  title?: string;
  children: ReactNode;
  className?: string;
}

const VARIANT_CLASSES: Record<AlertVariant, string> = {
  error: "border-red-200 bg-red-50 text-red-800",
  success: "border-emerald-200 bg-emerald-50 text-emerald-800",
  info: "border-blue-200 bg-blue-50 text-blue-800",
  warning: "border-amber-200 bg-amber-50 text-amber-800",
};

/**
 * Render an alert banner with role="alert".
 * @param props AlertProps with variant, optional title, and children.
 * @returns Alert container.
 */
export function Alert({
  variant = "info",
  title,
  children,
  className = "",
}: AlertProps) {
  return (
    <div
      role="alert"
      className={`rounded-md border px-4 py-3 text-sm ${VARIANT_CLASSES[variant]} ${className}`}
    >
      {title && <p className="mb-1 font-semibold">{title}</p>}
      <div>{children}</div>
    </div>
  );
}
