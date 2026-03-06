export type SourceType = "filing" | "news" | "market";

export interface Citation {
  citation_id: string;
  source_title: string;
  source_url: string;
  source_type: SourceType;
  snippet: string;
  section?: string | null;
  date?: string | null;
}

export interface RAGDocument {
  id: string;
  text: string;
  source_type: SourceType;
  source_title: string;
  source_url: string;
  section?: string | null;
  date?: string | null;
}

export interface NewsTopic {
  topic: string;
  summary: string;
  headlines: string[];
  citation_ids: string[];
}

export interface PricePoint {
  date: string;
  close: number;
}

export interface PriceInsights {
  current_price: number;
  week_return_pct: number;
  month_return_pct: number;
  avg_daily_return_pct: number;
  rolling_volatility_pct: number;
  sma_20: number;
  sma_50: number;
  trend: string;
  series: PricePoint[];
}

export interface Fundamentals {
  revenue: number | null;
  net_income: number | null;
  eps: number | null;
  period: string | null;
  currency: string;
}

export interface VerifierStatus {
  passed: boolean;
  errors: string[];
}

export interface InvestmentReport {
  run_id: string;
  ticker: string;
  company_name: string;
  created_at: string;
  executive_summary: string;
  business_overview: string;
  key_financial_highlights: string[];
  fundamentals: Fundamentals;
  filing_summary: string;
  news_summary: string;
  news_topics: NewsTopic[];
  price_insights: PriceInsights;
  risks: string[];
  catalysts: string[];
  bull_case: string[];
  bear_case: string[];
  recommendation: "BUY" | "HOLD" | "SELL" | string;
  confidence: number;
  what_would_change_view: string[];
  section_citations: Record<string, string[]>;
  citations: Citation[];
  raw_sources: RAGDocument[];
  verifier_status: VerifierStatus;
}

export interface AnalyzeRequest {
  ticker: string;
  days: number;
}

export interface AnalyzeResponse {
  run_id: string;
  status: "queued" | "completed" | "failed";
}

export interface JobStatusResponse {
  run_id: string;
  status: "queued" | "running" | "completed" | "failed";
  error?: string | null;
}

export interface HistoryItem {
  run_id: string;
  ticker: string;
  company_name: string;
  created_at: string;
  recommendation: string;
  confidence: number;
}

export interface HistoryResponse {
  items: HistoryItem[];
}

export interface SourcesResponse {
  run_id: string;
  citations: Citation[];
  raw_sources: RAGDocument[];
}

export const isInvestmentReport = (payload: unknown): payload is InvestmentReport => {
  if (!payload || typeof payload !== "object") return false;
  return "executive_summary" in payload && "recommendation" in payload && "citations" in payload;
};
