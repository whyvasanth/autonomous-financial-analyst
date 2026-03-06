"use client";

import { useEffect, useMemo, useState } from "react";

import { getReport, getSources } from "@/lib/api";
import { isInvestmentReport, type InvestmentReport, type SourcesResponse } from "@/types/report";
import { LoadingState } from "@/components/loading-state";
import { FundamentalsTable } from "@/components/fundamentals-table";
import { NewsTopics } from "@/components/news-topics";
import { RecommendationCard } from "@/components/recommendation-card";
import { PriceChart } from "@/components/price-chart";
import { SourcesPanel } from "@/components/sources-panel";
import { SummaryCard } from "@/components/summary-card";
import { ListSection, MetricPill, TermLabel } from "@/components/sections";
import { TldrCard } from "@/components/tldr-card";

export function ReportDashboard({ runId }: { runId: string }) {
  const [report, setReport] = useState<InvestmentReport | null>(null);
  const [sources, setSources] = useState<SourcesResponse | null>(null);
  const [status, setStatus] = useState<"loading" | "queued" | "ready" | "failed">("loading");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    let timer: ReturnType<typeof setTimeout> | null = null;

    const poll = async () => {
      try {
        const payload = await getReport(runId);
        if (!mounted) return;

        if (isInvestmentReport(payload)) {
          setReport(payload);
          setStatus("ready");
          try {
            const src = await getSources(runId);
            if (mounted) setSources(src);
          } catch {
            if (mounted) {
              setSources({ run_id: payload.run_id, citations: payload.citations, raw_sources: payload.raw_sources });
            }
          }
          return;
        }

        if (payload.status === "failed") {
          setStatus("failed");
          setError(payload.error ?? "Analysis job failed.");
          return;
        }

        setStatus("queued");
        timer = setTimeout(poll, 2500);
      } catch (err) {
        setStatus("failed");
        setError(err instanceof Error ? err.message : "Failed to fetch report.");
      }
    };

    poll();

    return () => {
      mounted = false;
      if (timer) clearTimeout(timer);
    };
  }, [runId]);

  const createdAt = useMemo(() => {
    if (!report) return "";
    return new Date(report.created_at).toLocaleString();
  }, [report]);

  if (status === "loading" || status === "queued") {
    return <LoadingState message="Analysis running. Fetching multi-agent report..." />;
  }

  if (status === "failed") {
    return (
      <section className="card border border-red-200 bg-red-50 text-red-900">
        <h2 className="text-lg font-semibold">Report Failed</h2>
        <p className="mt-2 text-sm">{error}</p>
      </section>
    );
  }

  if (!report) {
    return <section className="card">No report payload found for run ID {runId}.</section>;
  }

  return (
    <div className="space-y-6">
      <section className="card">
        <h1 className="text-3xl font-bold [font-family:var(--font-heading)]">
          {report.ticker} - {report.company_name}
        </h1>
        <p className="mt-1 text-sm text-slate-600">Run ID: {report.run_id}</p>
        <p className="text-sm text-slate-600">Created: {createdAt}</p>

        <div className="mt-4 grid gap-3 md:grid-cols-4">
          <MetricPill
            label="Current Price"
            value={`$${report.price_insights.current_price.toFixed(2)}`}
            help="Most recent closing stock price."
          />
          <MetricPill
            label="1W Return"
            value={`${report.price_insights.week_return_pct.toFixed(2)}%`}
            help="How much the stock moved over roughly the last 5 trading days."
          />
          <MetricPill
            label="1M Return"
            value={`${report.price_insights.month_return_pct.toFixed(2)}%`}
            help="How much the stock moved over roughly the last month."
          />
          <MetricPill
            label="Trend"
            value={report.price_insights.trend}
            help="Simple direction signal based on moving-average positioning."
          />
        </div>
      </section>

      <TldrCard
        companyName={report.company_name}
        recommendation={report.recommendation}
        businessOverview={report.business_overview}
        newsSummary={report.news_summary}
      />

      <div className="grid gap-6 lg:grid-cols-3">
        <div>
          <RecommendationCard recommendation={report.recommendation} confidence={report.confidence} />
          <p className="mt-2 text-sm text-slate-600">
            <TermLabel
              label={`Confidence: ${(report.confidence * 100).toFixed(0)}%`}
              help="Higher confidence means agents and evidence agree more strongly."
            />
          </p>
        </div>
        <div className="lg:col-span-2">
          <SummaryCard
            title="Executive Summary"
            content={report.executive_summary}
            citationIds={report.section_citations.executive_summary}
          />
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <FundamentalsTable fundamentals={report.fundamentals} />
        <PriceChart series={report.price_insights.series} />
      </div>

      <SummaryCard
        title="Business Overview"
        content={report.business_overview}
        citationIds={report.section_citations.business_overview}
      />

      <SummaryCard
        title="Filing Summary"
        content={report.filing_summary}
        citationIds={report.section_citations.filing_summary}
      />

      <SummaryCard
        title="News Summary"
        content={report.news_summary}
        citationIds={report.section_citations.news_summary}
      />

      <NewsTopics topics={report.news_topics} />

      <div className="grid gap-6 lg:grid-cols-2">
        <ListSection title="Risks" items={report.risks} />
        <ListSection title="Catalysts" items={report.catalysts} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <ListSection title="Bull Case" items={report.bull_case} />
        <ListSection title="Bear Case" items={report.bear_case} />
      </div>

      <ListSection title="What Would Change The View" items={report.what_would_change_view} />

      <section className={`card ${report.verifier_status.passed ? "border border-emerald-200" : "border border-amber-300"}`}>
        <h3 className="section-title">Verifier Status</h3>
        <p className="mt-2 text-sm">
          {report.verifier_status.passed
            ? "Pass: report schema and citation checks succeeded."
            : "Warning: verifier found issues."}
        </p>
        {!report.verifier_status.passed && (
          <ul className="mt-2 space-y-1 text-sm text-amber-800">
            {report.verifier_status.errors.map((issue) => (
              <li key={issue}>- {issue}</li>
            ))}
          </ul>
        )}
      </section>

      {sources ? <SourcesPanel sources={sources} /> : null}
    </div>
  );
}