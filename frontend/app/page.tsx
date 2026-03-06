import { AnalyzeForm } from "@/components/analyze-form";

export default function HomePage() {
  return (
    <main className="space-y-6 py-8">
      <section className="card relative overflow-hidden">
        <div className="pointer-events-none absolute -right-24 -top-20 h-60 w-60 rounded-full bg-teal-100 blur-2xl" />
        <h1 className="text-3xl font-bold [font-family:var(--font-heading)] md:text-4xl">
          Autonomous Financial Analyst
        </h1>
        <p className="mt-3 max-w-3xl text-slate-700">
          Run a multi-agent analysis pipeline that combines SEC filings, GDELT news, yfinance market data, and RAG retrieval to produce an evidence-backed investment memo.
        </p>
      </section>

      <section className="card">
        <h2 className="section-title">Generate New Report</h2>
        <AnalyzeForm />
      </section>
    </main>
  );
}
