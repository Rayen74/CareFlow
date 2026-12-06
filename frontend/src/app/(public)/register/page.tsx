/**
 * Public patient registration page composing the RegisterForm.
 *
 * Exports:
 * - RegisterPage (default)
 */

import { RegisterForm } from "@/features/auth/components/RegisterForm";

/**
 * Render the `/register` page.
 */
export default function RegisterPage() {
  return (
    <main className="flex min-h-screen items-center justify-center px-4 py-12">
      <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="mb-6 text-center">
          <h1 className="text-2xl font-bold text-slate-900">Create Account</h1>
          <p className="mt-1 text-sm text-slate-600">
            Register as a FlowCare patient
          </p>
        </div>
        <RegisterForm />
      </div>
    </main>
  );
}
