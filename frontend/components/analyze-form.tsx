"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

import { analyzeTicker } from "@/lib/api";

export function AnalyzeForm() {
  const router = useRouter();
  const [ticker, setTicker] = useState("NVDA");
  const [days, setDays] = useState(14);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const response = await analyzeTicker({ ticker, days });
      router.push(`/report/${response.run_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start analysis");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="mt-5 grid gap-4 md:grid-cols-3">
      <label className="flex flex-col gap-2 text-sm font-medium">
        Ticker
        <input
          value={ticker}
          onChange={(e) => setTicker(e.target.value.toUpperCase())}
          placeholder="AAPL"
          className="rounded-xl border border-slate-300 px-3 py-2 outline-none ring-teal-500 transition focus:ring"
          required
        />
      </label>

      <label className="flex flex-col gap-2 text-sm font-medium">
        News Lookback (days)
        <input
          type="number"
          min={1}
          max={60}
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
          className="rounded-xl border border-slate-300 px-3 py-2 outline-none ring-teal-500 transition focus:ring"
          required
        />
      </label>

      <div className="flex items-end">
        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-xl bg-accent px-4 py-2.5 font-semibold text-white transition hover:bg-teal-700 disabled:cursor-not-allowed disabled:bg-slate-400"
        >
          {loading ? "Running Analysis..." : "Generate Report"}
        </button>
      </div>

      {error && <p className="md:col-span-3 text-sm text-red-700">{error}</p>}
    </form>
  );
}
