import Link from "next/link";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-8 px-6 text-center">
      <div className="space-y-2">
        <h1 className="text-6xl font-bold tracking-tight text-ghost-500">Séance</h1>
        <p className="text-lg text-mist">Meet the ghosts around you.</p>
      </div>
      <div className="flex gap-4">
        <Link
          href="/login"
          className="rounded-lg bg-ghost-600 px-6 py-2.5 font-medium hover:bg-ghost-500 transition-colors"
        >
          Sign in
        </Link>
        <Link
          href="/register"
          className="rounded-lg border border-ghost-600 px-6 py-2.5 font-medium hover:bg-ghost-900 transition-colors"
        >
          Create account
        </Link>
      </div>
    </main>
  );
}
