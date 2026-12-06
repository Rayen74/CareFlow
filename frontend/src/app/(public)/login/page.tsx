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

/**
 * Render the `/login` page.
 * @param props Search params to detect post-registration redirect.
 */
export default function LoginPage({ searchParams }: LoginPageProps) {
  return (
    <main className="flex min-h-screen items-center justify-center px-4 py-12">
      <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="mb-6 text-center">
          <h1 className="text-2xl font-bold text-slate-900">FlowCare</h1>
          <p className="mt-1 text-sm text-slate-600">
            Sign in to your clinic account
          </p>
        </div>
        <Suspense fallback={<LoginForm />}>
          <LoginContent searchParams={searchParams} />
        </Suspense>
      </div>
    </main>
  );
}
