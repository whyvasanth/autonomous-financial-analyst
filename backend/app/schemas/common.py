from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Citation(BaseModel):
    citation_id: str
    source_title: str
    source_url: str
    source_type: Literal["filing", "news", "market"]
    snippet: str
    section: str | None = None
    date: str | None = None


class RAGDocument(BaseModel):
    id: str
    text: str
    source_type: Literal["filing", "news", "market"]
    source_title: str
    source_url: str
    section: str | None = None
    date: str | None = None


class NewsTopic(BaseModel):
    topic: str
    summary: str
    headlines: list[str] = Field(default_factory=list)
    citation_ids: list[str] = Field(default_factory=list)


class PricePoint(BaseModel):
    date: str
    close: float


class PriceInsights(BaseModel):
    current_price: float
    week_return_pct: float
    month_return_pct: float
    avg_daily_return_pct: float
    rolling_volatility_pct: float
    sma_20: float
    sma_50: float
    trend: str
    series: list[PricePoint] = Field(default_factory=list)


class Fundamentals(BaseModel):
    revenue: float | None = None
    net_income: float | None = None
    eps: float | None = None
    period: str | None = None
    currency: str = "USD"


class VerifierStatus(BaseModel):
    passed: bool
    errors: list[str] = Field(default_factory=list)
