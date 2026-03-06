from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4


def generate_run_id(ticker: str) -> str:
    return f"{ticker.upper()}-{uuid4().hex[:12]}"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
