/**
 * Accessible form input primitive with optional leading icon, trailing element,
 * label, and validation error display.
 *
 * Exports:
 * - Input, InputProps
 */

import { useId, type InputHTMLAttributes, type ReactNode } from "react";
import { AlertIcon } from "@/components/icons/Icons";

export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string;
  error?: string;
  leadingIcon?: ReactNode;
  trailingElement?: ReactNode;
}

/**
 * Render a labeled input field with optional icons and inline error message.
 * @param props InputProps including label, optional error, and icon slots.
 * @returns Labeled input container.
 */
export function Input({
  label,
  error,
  leadingIcon,
  trailingElement,
  id,
  className = "",
  ...rest
}: InputProps) {
  const generatedId = useId();
  const inputId = id ?? generatedId;
  const errorId = `${inputId}-error`;

  const paddingLeft = leadingIcon ? "pl-10" : "pl-3.5";
  const paddingRight = trailingElement ? "pr-11" : "pr-3.5";

  return (
    <div className="flex flex-col gap-1.5">
      <label
        htmlFor={inputId}
        className="text-sm font-medium text-slate-700"
      >
        {label}
      </label>
      <div className="relative flex items-center">
        {leadingIcon && (
          <span
            aria-hidden="true"
            className="pointer-events-none absolute left-3 text-slate-400"
          >
            {leadingIcon}
          </span>
        )}
        <input
          id={inputId}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? errorId : undefined}
          className={`w-full rounded-lg border bg-white py-2.5 text-sm text-slate-900 transition-colors placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-offset-1 disabled:cursor-not-allowed disabled:bg-slate-100 ${paddingLeft} ${paddingRight} ${
            error
              ? "border-red-500 focus:ring-red-500"
              : "border-slate-300 focus:border-brand-600 focus:ring-brand-500/30"
          } ${className}`}
          {...rest}
        />
        {trailingElement && (
          <div className="absolute right-2.5 flex items-center">
            {trailingElement}
          </div>
        )}
      </div>
      {error && (
        <p
          id={errorId}
          role="alert"
          className="flex items-center gap-1.5 text-xs text-red-600"
        >
          <AlertIcon className="h-3.5 w-3.5 shrink-0" />
          <span>{error}</span>
        </p>
      )}
    </div>
  );
}
