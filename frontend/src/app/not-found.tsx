import Link from "next/link";
import { ArrowLeft } from "lucide-react";

export default function NotFound() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-canvas px-4 text-center">
      <h1 className="text-3xl font-semibold text-white">Page not found</h1>
      <p className="mt-2 max-w-md text-sm text-slate-300">
        The page you&apos;re looking for isn&apos;t here—or your ephemeral session may
        have expired.
      </p>
      <Link
        href="/"
        className="mt-6 inline-flex items-center gap-2 rounded-full bg-sage-600 px-5 py-2.5 text-xs font-semibold text-white transition hover:bg-sage-700"
      >
        <ArrowLeft className="h-3.5 w-3.5" />
        Back to LabLens
      </Link>
    </div>
  );
}
