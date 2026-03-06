"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { getHistory } from "@/lib/api";
import type { HistoryItem } from "@/types/report";
import { LoadingState } from "@/components/loading-state";

export function HistoryList() {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getHistory()
      .then((res) => setItems(res.items))
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load history"))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <LoadingState message="Loading report history..." />;
  }

  if (error) {
    return <section className="card text-red-700">{error}</section>;
  }

  if (items.length === 0) {
    return <section className="card text-slate-600">No previous reports yet.</section>;
  }

  return (
    <section className="card">
      <ul className="divide-y divide-slate-100">
        {items.map((item) => (
          <li key={item.run_id} className="flex flex-wrap items-center justify-between gap-3 py-3">
            <div>
              <p className="font-semibold text-slate-900">
                {item.ticker} � {item.company_name}
              </p>
              <p className="text-sm text-slate-600">{new Date(item.created_at).toLocaleString()}</p>
            </div>
            <div className="flex items-center gap-3">
              <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
                {item.recommendation} ({Math.round(item.confidence * 100)}%)
              </span>
              <Link className="text-sm font-semibold text-teal-700 hover:underline" href={`/report/${item.run_id}`}>
                Open
              </Link>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
