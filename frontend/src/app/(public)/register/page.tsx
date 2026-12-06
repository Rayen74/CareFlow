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
    <section className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-lg shadow-slate-200/60 sm:p-8">
      <div className="mb-6">
        <h2 className="text-2xl font-bold tracking-tight text-slate-900">
          Create account
        </h2>
        <p className="mt-1.5 text-sm text-slate-600">
          Register as a FlowCare patient
        </p>
      </div>
      <RegisterForm />
    </section>
  );
}
