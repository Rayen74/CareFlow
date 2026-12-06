/**
 * Public login page composing the LoginForm inside a Suspense boundary.
 *
 * Exports:
 * - LoginPage (default)
 */

import { Suspense } from "react";
import { LoginForm } from "@/features/auth/components/LoginForm";

interface LoginPageProps {
  searchParams: Promise<{ registered?: string }>;
}

async function LoginContent({ searchParams }: LoginPageProps) {
  const params = await searchParams;
  const registeredSuccess = params.registered === "1";
  return <LoginForm registeredSuccess={registeredSuccess} />;
}

function LoginFormSkeleton() {
  return (
    <div aria-hidden="true" className="flex flex-col gap-4">
      <div className="h-16 rounded-lg bg-slate-100" />
      <div className="h-16 rounded-lg bg-slate-100" />
      <div className="mt-2 h-10 rounded-md bg-slate-200" />
    </div>
  );
}

/**
 * Render the `/login` page.
 * @param props Search params to detect post-registration redirect.
 */
export default function LoginPage({ searchParams }: LoginPageProps) {
  return (
    <section className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-lg shadow-slate-200/60 sm:p-8">
      <div className="mb-6">
        <h2 className="text-2xl font-bold tracking-tight text-slate-900">
          Welcome back
        </h2>
        <p className="mt-1.5 text-sm text-slate-600">
          Sign in to manage appointments and patient flow
        </p>
      </div>
      <Suspense fallback={<LoginFormSkeleton />}>
        <LoginContent searchParams={searchParams} />
      </Suspense>
    </section>
  );
}
