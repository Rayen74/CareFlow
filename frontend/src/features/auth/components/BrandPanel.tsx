/**
 * Brand panel displayed on the left side of the desktop auth split screen
 * and as a compact header on mobile/tablet viewports.
 *
 * Exports:
 * - BrandPanel
 */

import type { ReactNode } from "react";
import { Logo } from "@/components/brand/Logo";
import {
  CalendarIcon,
  QueueIcon,
  ShieldIcon,
} from "@/components/icons/Icons";
import { FeatureItem } from "@/features/auth/components/FeatureItem";

interface FeatureHighlight {
  title: string;
  description: string;
  icon: ReactNode;
}

const FEATURES: readonly FeatureHighlight[] = [
  {
    title: "Smart scheduling",
    description:
      "Coordinate clinic appointments without double-bookings or gaps.",
    icon: <CalendarIcon className="h-5 w-5" />,
  },
  {
    title: "Live patient queue",
    description:
      "Track check-ins and room readiness in real time across the clinic.",
    icon: <QueueIcon className="h-5 w-5" />,
  },
  {
    title: "Role-based access",
    description:
      "Dedicated workspaces for patients, receptionists, medical staff, and admins.",
    icon: <ShieldIcon className="h-5 w-5" />,
  },
];

/**
 * Render the FlowCare healthcare brand panel with gradient backdrop and feature list.
 * @returns Responsive brand panel.
 */
export function BrandPanel() {
  return (
    // Dark teal-to-blue gradient (brand-800 -> brand-accent) ensures >= 4.5:1 AA contrast for white/brand-100 text.
    <aside className="relative overflow-hidden bg-gradient-to-br from-brand-800 via-brand-700 to-brand-accent px-6 py-6 text-white lg:flex lg:w-[52%] lg:flex-col lg:justify-between lg:px-12 lg:py-12">
      {/* Decorative blurred circles for depth; hidden from assistive tech */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -top-24 -right-24 h-72 w-72 rounded-full bg-white/10 blur-3xl"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -bottom-24 -left-24 h-72 w-72 rounded-full bg-brand-300/15 blur-3xl"
      />

      <div className="relative z-10">
        <Logo variant="light" size="md" />
      </div>

      <div className="relative z-10 mt-10 hidden lg:block">
        <h1 className="text-3xl font-bold tracking-tight text-white xl:text-4xl">
          Better organization. Shorter waits.
        </h1>
        <p className="mt-4 max-w-md text-base leading-relaxed text-brand-100">
          FlowCare brings clinic scheduling, patient check-in, and care team
          coordination into one calm, reliable workspace.
        </p>

        <ul className="mt-8 space-y-5">
          {FEATURES.map((feature) => (
            <FeatureItem
              key={feature.title}
              icon={feature.icon}
              title={feature.title}
              description={feature.description}
            />
          ))}
        </ul>
      </div>

      <p className="relative z-10 mt-10 hidden text-xs text-brand-200 lg:block">
        FlowCare Clinic Platform
      </p>
    </aside>
  );
}
