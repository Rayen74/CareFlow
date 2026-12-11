/**
 * Login form component with client-side validation and server error handling.
 *
 * Exports:
 * - LoginForm, LoginFormProps
 */

"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { MailIcon } from "@/components/icons/Icons";
import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { PasswordInput } from "@/components/ui/PasswordInput";
import { validateLoginForm } from "@/features/auth/schemas/validation";
import { ROUTES } from "@/lib/auth/permissions";
import { useAuth } from "@/providers/AuthProvider";
import { ApiError } from "@/types/api";

export interface LoginFormProps {
  registeredSuccess?: boolean;
}

/**
 * Render the email/password login form.
 * @param props LoginFormProps with optional registeredSuccess flag.
 * @returns Login form element.
 */
export function LoginForm({ registeredSuccess = false }: LoginFormProps) {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [loginSuccess, setLoginSuccess] = useState(false);
  const [isPending, setIsPending] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);

    const errors = validateLoginForm(email, password);
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) {
      return;
    }

    setIsPending(true);
    try {
      await login(email.trim(), password);
      setLoginSuccess(true);
    } catch (err) {
      if (err instanceof ApiError) {
        setFormError(err.message);
        if (Object.keys(err.fieldErrors).length > 0) {
          setFieldErrors(err.fieldErrors);
        }
      } else {
        setFormError("An unexpected error occurred. Please try again.");
      }
    } finally {
      setIsPending(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-4">
      {registeredSuccess && (
        <Alert variant="success" className="animate-fade-slide-in">
          Account created successfully. Please sign in.
        </Alert>
      )}
      {loginSuccess && (
        <Alert variant="success" className="animate-fade-slide-in">
          Signed in successfully. Redirecting...
        </Alert>
      )}
      {formError && (
        <Alert variant="error" className="animate-fade-slide-in">
          {formError}
        </Alert>
      )}

      <Input
        label="Email"
        type="email"
        name="email"
        autoComplete="email"
        placeholder="you@example.com"
        leadingIcon={<MailIcon className="h-4 w-4" />}
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        error={fieldErrors.email}
        disabled={isPending}
      />

      <PasswordInput
        label="Password"
        name="password"
        autoComplete="current-password"
        placeholder="Enter your password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        error={fieldErrors.password}
        disabled={isPending}
      />

      <Button type="submit" isLoading={isPending} className="mt-2 w-full py-2.5">
        Sign in
      </Button>

      <p className="pt-1 text-center text-sm text-slate-600">
        New patient?{" "}
        <Link
          href={ROUTES.REGISTER}
          className="font-medium text-brand-700 hover:underline focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-500"
        >
          Create an account
        </Link>
      </p>
    </form>
  );
}
