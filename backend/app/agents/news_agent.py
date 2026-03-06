from __future__ import annotations

import logging
import re
from collections import defaultdict

from app.schemas.agent_outputs import NewsAgentOutput
from app.schemas.common import Citation, NewsTopic, RAGDocument
from app.services.gdelt_service import GDELTService

logger = logging.getLogger(__name__)


class NewsAgent:
    TOPIC_KEYWORDS = {
        "Earnings & Guidance": ["earnings", "guidance", "profit", "revenue", "quarter"],
        "Products & Innovation": ["launch", "ai", "chip", "platform", "product", "model"],
        "Partnerships & Deals": ["partnership", "deal", "acquire", "merger", "collaboration"],
        "Regulation & Legal": ["lawsuit", "probe", "investigation", "regulator", "antitrust"],
        "Macro & Market": ["inflation", "rates", "economy", "demand", "supply", "market"],
    }

    def __init__(self, gdelt_service: GDELTService) -> None:
        self.gdelt_service = gdelt_service

    def analyze(self, ticker: str, company_name: str, days: int) -> NewsAgentOutput:
        try:
            articles = self.gdelt_service.fetch_recent_news(ticker=ticker, company_name=company_name, days=days)
            deduped = self._deduplicate(articles)
            if not deduped:
                raise ValueError("No news items returned")

            citations: list[Citation] = []
            documents: list[RAGDocument] = []
            topic_buckets: dict[str, list[dict[str, str]]] = defaultdict(list)

            for i, article in enumerate(deduped, start=1):
                title = article.get("title") or f"{ticker} news item {i}"
                url = article.get("url") or "https://www.gdeltproject.org/"
                date = article.get("seendate") or ""
                topic = self._assign_topic(title)
                topic_buckets[topic].append(article)

                citation_id = f"N{i}"
                citations.append(
                    Citation(
                        citation_id=citation_id,
                        source_title=title,
                        source_url=url,
                        source_type="news",
                        snippet=title,
                        section=topic,
                        date=date,
                    )
                )
                documents.append(
                    RAGDocument(
                        id=f"news-{i}",
                        text=f"{title}. Source: {article.get('domain', 'unknown')}.",
                        source_type="news",
                        source_title=title,
                        source_url=url,
                        section=topic,
                        date=date,
                    )
                )

            citation_lookup = {c.source_url: c.citation_id for c in citations}
            topics: list[NewsTopic] = []
            for topic, items in sorted(topic_buckets.items(), key=lambda kv: len(kv[1]), reverse=True):
                headlines = [item.get("title", "") for item in items[:4] if item.get("title")]
                cite_ids = [citation_lookup.get(item.get("url", ""), "") for item in items[:4]]
                topics.append(
                    NewsTopic(
                        topic=topic,
                        summary=f"{len(items)} related article(s) in the last {days} day(s).",
                        headlines=headlines,
                        citation_ids=[c for c in cite_ids if c],
                    )
                )

            dominant = ", ".join([t.topic for t in topics[:3]]) if topics else "General coverage"
            summary = f"Recent coverage for {ticker.upper()} is concentrated around: {dominant}."

            return NewsAgentOutput(
                news_summary=summary,
                news_topics=topics,
                documents=documents,
                citations=citations,
            )

        except Exception as exc:
            logger.warning("News agent fallback activated for %s: %s", ticker, exc)
            return self._fallback(ticker, days)

    def _deduplicate(self, articles: list[dict[str, str]]) -> list[dict[str, str]]:
        seen: set[str] = set()
        deduped: list[dict[str, str]] = []
        for article in articles:
            key = article.get("url") or re.sub(r"\W+", "", (article.get("title") or "").lower())
            if not key or key in seen:
                continue
            seen.add(key)
            deduped.append(article)
        return deduped

    def _assign_topic(self, title: str) -> str:
        lowered = title.lower()
        for topic, keywords in self.TOPIC_KEYWORDS.items():
            if any(keyword in lowered for keyword in keywords):
                return topic
        return "General"

    def _fallback(self, ticker: str, days: int) -> NewsAgentOutput:
        titles = [
            f"{ticker.upper()} management reiterates long-term strategy",
            f"Analysts discuss {ticker.upper()} demand outlook",
        ]
        citations: list[Citation] = []
        docs: list[RAGDocument] = []
        for i, title in enumerate(titles, start=1):
            cid = f"NMOCK{i}"
            url = "https://www.gdeltproject.org/"
            citations.append(
                Citation(
                    citation_id=cid,
                    source_title=title,
                    source_url=url,
                    source_type="news",
                    snippet=title,
                    section="General",
                )
            )
            docs.append(
                RAGDocument(
                    id=f"news-mock-{i}",
                    text=title,
                    source_type="news",
                    source_title=title,
                    source_url=url,
                    section="General",
                )
            )

        topic = NewsTopic(
            topic="General",
            summary=f"Fallback mode: generated {len(titles)} deterministic headlines for the last {days} day window.",
            headlines=titles,
            citation_ids=[c.citation_id for c in citations],
        )
        return NewsAgentOutput(
            news_summary="Used deterministic fallback news summary due to missing GDELT response.",
            news_topics=[topic],
            documents=docs,
            citations=citations,
        )
