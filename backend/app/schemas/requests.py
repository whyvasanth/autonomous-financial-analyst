from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class AnalyzeRequest(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=10)
    days: int = Field(default=14, ge=1, le=60)

    @field_validator("ticker")
    @classmethod
    def normalize_ticker(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if not cleaned.replace(".", "").isalnum():
            raise ValueError("Ticker must be alphanumeric")
        return cleaned


class AnalyzeResponse(BaseModel):
    run_id: str
    status: Literal["queued", "completed", "failed"]


class JobStatusResponse(BaseModel):
    run_id: str
    status: Literal["queued", "running", "completed", "failed"]
    error: str | None = None
