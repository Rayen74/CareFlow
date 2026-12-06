/**
 * Feature highlight row for the authentication brand panel.
 *
 * Exports:
 * - FeatureItem, FeatureItemProps
 */

import type { ReactNode } from "react";

export interface FeatureItemProps {
  icon: ReactNode;
  title: string;
  description: string;
}

/**
 * Render a single feature highlight with an icon, title, and short description.
 * @param props FeatureItemProps with icon, title, and description.
 * @returns Feature row element.
 */
export function FeatureItem({ icon, title, description }: FeatureItemProps) {
  return (
    <li className="flex items-start gap-3.5">
      <div
        aria-hidden="true"
        className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-white/15 text-brand-100 ring-1 ring-white/20"
      >
        {icon}
      </div>
      <div>
        <h3 className="text-sm font-semibold text-white">{title}</h3>
        <p className="mt-0.5 text-sm leading-relaxed text-brand-100">
          {description}
        </p>
      </div>
    </li>
  );
}
