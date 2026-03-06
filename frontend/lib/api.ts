import type {
  AnalyzeRequest,
  AnalyzeResponse,
  HistoryResponse,
  InvestmentReport,
  JobStatusResponse,
  SourcesResponse,
} from "@/types/report";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function parseJson<T>(response: Response): Promise<T> {
  const data = await response.json();
  return data as T;
}

export async function analyzeTicker(payload: AnalyzeRequest): Promise<AnalyzeResponse> {
  const response = await fetch(`${API_BASE}/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
    cache: "no-store",
  });

  if (!response.ok) {
    const err = await response.text();
    throw new Error(`Analyze request failed: ${err}`);
  }

  return parseJson<AnalyzeResponse>(response);
}

export async function getReport(runId: string): Promise<InvestmentReport | JobStatusResponse> {
  const response = await fetch(`${API_BASE}/report/${runId}`, {
    method: "GET",
    cache: "no-store",
  });

  if (response.status === 202) {
    return parseJson<JobStatusResponse>(response);
  }

  if (!response.ok) {
    if (response.status === 500) {
      return parseJson<JobStatusResponse>(response);
    }
    const err = await response.text();
    throw new Error(`Failed to fetch report ${runId}: ${err}`);
  }

  return parseJson<InvestmentReport>(response);
}

export async function getHistory(): Promise<HistoryResponse> {
  const response = await fetch(`${API_BASE}/history`, { cache: "no-store" });
  if (!response.ok) {
    const err = await response.text();
    throw new Error(`Failed to fetch history: ${err}`);
  }
  return parseJson<HistoryResponse>(response);
}

export async function getSources(runId: string): Promise<SourcesResponse> {
  const response = await fetch(`${API_BASE}/report/${runId}/sources`, { cache: "no-store" });
  if (!response.ok) {
    const err = await response.text();
    throw new Error(`Failed to fetch sources for ${runId}: ${err}`);
  }
  return parseJson<SourcesResponse>(response);
}
