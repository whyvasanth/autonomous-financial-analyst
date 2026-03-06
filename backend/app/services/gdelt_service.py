from __future__ import annotations

from datetime import datetime, timedelta, timezone

import requests


class GDELTService:
    BASE_URL = "https://api.gdeltproject.org/api/v2/doc/doc"

    def __init__(self, timeout_sec: int = 20) -> None:
        self.timeout_sec = timeout_sec

    def fetch_recent_news(self, ticker: str, company_name: str, days: int, max_records: int = 30) -> list[dict[str, str]]:
        end = datetime.now(timezone.utc)
        start = end - timedelta(days=days)

        query = f'("{ticker}" OR "{company_name}") lang:English'
        params = {
            "query": query,
            "mode": "ArtList",
            "format": "json",
            "sort": "HybridRel",
            "maxrecords": str(max_records),
            "startdatetime": start.strftime("%Y%m%d%H%M%S"),
            "enddatetime": end.strftime("%Y%m%d%H%M%S"),
        }

        response = requests.get(self.BASE_URL, params=params, timeout=self.timeout_sec)
        response.raise_for_status()
        payload = response.json()

        articles = payload.get("articles", [])
        out: list[dict[str, str]] = []
        for article in articles:
            out.append(
                {
                    "title": str(article.get("title", "Untitled")),
                    "url": str(article.get("url", "")),
                    "domain": str(article.get("domain", "")),
                    "seendate": str(article.get("seendate", "")),
                    "language": str(article.get("language", "")),
                    "sourcecountry": str(article.get("sourcecountry", "")),
                }
            )
        return out
