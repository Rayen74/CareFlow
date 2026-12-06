/**
 * Reusable FlowCare brand logo combining an inline SVG medical-flow mark and wordmark.
 *
 * Exports:
 * - Logo, LogoProps
 */

export interface LogoProps {
  variant?: "light" | "dark";
  size?: "sm" | "md";
}

/**
 * Render the FlowCare logo mark and wordmark.
 * @param props LogoProps with optional light/dark variant and size.
 * @returns Logo container.
 */
export function Logo({ variant = "dark", size = "md" }: LogoProps) {
  const isLight = variant === "light";
  const boxSize = size === "sm" ? "h-8 w-8" : "h-10 w-10";
  const textSize = size === "sm" ? "text-lg" : "text-xl";

  return (
    <div className="inline-flex items-center gap-2.5">
      <div
        className={`flex items-center justify-center rounded-xl ${boxSize} ${
          isLight
            ? "bg-white/15 text-white ring-1 ring-white/25"
            : "bg-brand-600 text-white shadow-sm"
        }`}
      >
        <svg
          className="h-5 w-5"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth={2}
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          {/* Medical cross + subtle flow curve */}
          <path d="M12 5v14" />
          <path d="M5 12h14" />
          <circle cx="12" cy="12" r="9" className="opacity-35" />
        </svg>
      </div>
      <span
        className={`font-semibold tracking-tight ${textSize} ${
          isLight ? "text-white" : "text-slate-900"
        }`}
      >
        FlowCare
      </span>
    </div>
  );
}
