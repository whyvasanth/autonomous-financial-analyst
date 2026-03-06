from __future__ import annotations

from pydantic import BaseModel, Field

from .common import Citation, Fundamentals, NewsTopic, PriceInsights, RAGDocument


class FilingsAgentOutput(BaseModel):
    company_name: str
    filing_summary: str
    important_sections: dict[str, str] = Field(default_factory=dict)
    fundamentals: Fundamentals
    documents: list[RAGDocument] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)


class NewsAgentOutput(BaseModel):
    news_summary: str
    news_topics: list[NewsTopic] = Field(default_factory=list)
    documents: list[RAGDocument] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)


class MarketAgentOutput(BaseModel):
    price_insights: PriceInsights
    market_summary: str
    documents: list[RAGDocument] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)


class DecisionAgentOutput(BaseModel):
    executive_summary: str
    business_overview: str
    key_financial_highlights: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    catalysts: list[str] = Field(default_factory=list)
    bull_case: list[str] = Field(default_factory=list)
    bear_case: list[str] = Field(default_factory=list)
    recommendation: str
    confidence: float
    what_would_change_view: list[str] = Field(default_factory=list)
    section_citations: dict[str, list[str]] = Field(default_factory=dict)


class VerifierOutput(BaseModel):
    passed: bool
    errors: list[str] = Field(default_factory=list)
