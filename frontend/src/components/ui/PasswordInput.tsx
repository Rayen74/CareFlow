/**
 * Accessible password input with visibility toggle, composing Input.
 *
 * Exports:
 * - PasswordInput, PasswordInputProps
 */

"use client";

import { useState } from "react";
import { EyeIcon, EyeOffIcon, LockIcon } from "@/components/icons/Icons";
import { Input, type InputProps } from "@/components/ui/Input";

export type PasswordInputProps = Omit<
  InputProps,
  "type" | "leadingIcon" | "trailingElement"
>;

/**
 * Render a password input with a leading lock icon and show/hide toggle button.
 * @param props PasswordInputProps forwarded to Input.
 * @returns Password input with accessible visibility toggle.
 */
export function PasswordInput(props: PasswordInputProps) {
  const [isVisible, setIsVisible] = useState(false);

  return (
    <Input
      {...props}
      type={isVisible ? "text" : "password"}
      leadingIcon={<LockIcon className="h-4 w-4" />}
      trailingElement={
        <button
          // Explicit type="button" prevents Enter or click from submitting the parent form.
          type="button"
          onClick={() => setIsVisible((prev) => !prev)}
          aria-label={isVisible ? "Hide password" : "Show password"}
          aria-pressed={isVisible}
          disabled={props.disabled}
          className="rounded-md p-1.5 text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-600 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-500 disabled:pointer-events-none disabled:opacity-50"
        >
          {isVisible ? (
            <EyeOffIcon className="h-4 w-4" />
          ) : (
            <EyeIcon className="h-4 w-4" />
          )}
        </button>
      }
    />
  );
}
