from __future__ import annotations

from pydantic import BaseModel, Field

from .common import Citation, Fundamentals, NewsTopic, PriceInsights, RAGDocument, VerifierStatus


class InvestmentReport(BaseModel):
    run_id: str
    ticker: str
    company_name: str
    created_at: str

    executive_summary: str
    business_overview: str
    key_financial_highlights: list[str] = Field(default_factory=list)

    fundamentals: Fundamentals
    filing_summary: str
    news_summary: str
    news_topics: list[NewsTopic] = Field(default_factory=list)
    price_insights: PriceInsights

    risks: list[str] = Field(default_factory=list)
    catalysts: list[str] = Field(default_factory=list)
    bull_case: list[str] = Field(default_factory=list)
    bear_case: list[str] = Field(default_factory=list)

    recommendation: str
    confidence: float
    what_would_change_view: list[str] = Field(default_factory=list)

    section_citations: dict[str, list[str]] = Field(default_factory=dict)
    citations: list[Citation] = Field(default_factory=list)
    raw_sources: list[RAGDocument] = Field(default_factory=list)

    verifier_status: VerifierStatus


class HistoryItem(BaseModel):
    run_id: str
    ticker: str
    company_name: str
    created_at: str
    recommendation: str
    confidence: float


class HistoryResponse(BaseModel):
    items: list[HistoryItem] = Field(default_factory=list)


class SourcesResponse(BaseModel):
    run_id: str
    citations: list[Citation] = Field(default_factory=list)
    raw_sources: list[RAGDocument] = Field(default_factory=list)
