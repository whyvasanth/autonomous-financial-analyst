import type { ReactNode } from "react";

export function TermLabel({ label, help }: { label: string; help?: string }) {
  return (
    <span className="inline-flex items-center gap-1">
      <span>{label}</span>
      {help ? (
        <span
          title={help}
          className="inline-flex h-4 w-4 items-center justify-center rounded-full border border-slate-300 text-[10px] font-bold text-slate-500"
          aria-label={`${label} explanation`}
        >
          i
        </span>
      ) : null}
    </span>
  );
}

export function ListSection({ title, items }: { title: string; items: string[] }) {
  return (
    <section className="card">
      <h3 className="section-title">{title}</h3>
      <ul className="mt-3 space-y-2 text-sm text-slate-700">
        {items.map((item, idx) => (
          <li key={`${title}-${idx}`}>- {item}</li>
        ))}
      </ul>
    </section>
  );
}

export function MetricPill({
  label,
  value,
  help,
}: {
  label: string;
  value: ReactNode;
  help?: string;
}) {
  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2">
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
        <TermLabel label={label} help={help} />
      </p>
      <p className="text-sm font-semibold text-slate-900">{value}</p>
    </div>
  );
}