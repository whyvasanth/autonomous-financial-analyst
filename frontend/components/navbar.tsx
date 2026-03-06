import Link from "next/link";

export function Navbar() {
  return (
    <header className="sticky top-0 z-20 mb-6 border-b border-slate-200/80 bg-bg/95 py-4 backdrop-blur">
      <nav className="flex items-center justify-between">
        <Link href="/" className="text-lg font-semibold [font-family:var(--font-heading)]">
          Autonomous Financial Analyst
        </Link>
        <div className="flex items-center gap-5 text-sm font-medium text-slate-700">
          <Link href="/">Home</Link>
          <Link href="/history">History</Link>
        </div>
      </nav>
    </header>
  );
}
