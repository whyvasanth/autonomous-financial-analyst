from __future__ import annotations

from collections import Counter

from app.schemas.agent_outputs import DecisionAgentOutput, FilingsAgentOutput, MarketAgentOutput, NewsAgentOutput
from app.services.llm_provider import LLMProvider


class DecisionAgent:
    POSITIVE_TERMS = {"beat", "growth", "partnership", "upgrade", "launch", "expansion", "record"}
    NEGATIVE_TERMS = {"lawsuit", "probe", "investigation", "downgrade", "decline", "delay", "risk"}

    def __init__(self, llm_provider: LLMProvider) -> None:
        self.llm_provider = llm_provider

    def analyze(
        self,
        ticker: str,
        filings: FilingsAgentOutput,
        news: NewsAgentOutput,
        market: MarketAgentOutput,
        business_chunks: list[str],
        risk_chunks: list[str],
    ) -> DecisionAgentOutput:
        fundamental_score = self._score_fundamentals(filings)
        market_score = self._score_market(market)
        news_score = self._score_news(news)
        total_score = fundamental_score + market_score + news_score

        if total_score >= 2:
            recommendation = "BUY"
        elif total_score <= -1:
            recommendation = "SELL"
        else:
            recommendation = "HOLD"

        confidence = round(min(0.92, 0.58 + 0.09 * abs(total_score)), 2)

        business_overview = self._compose_business_overview(filings, business_chunks)
        key_financial_highlights = self._build_financial_highlights(filings, market)
        risks = self._build_risks(news, risk_chunks)
        catalysts = self._build_catalysts(news, market)
        bull_case = self._build_bull_case(filings, market, news)
        bear_case = self._build_bear_case(market, news)

        executive_summary = (
            f"{ticker.upper()} is rated {recommendation} with {int(confidence * 100)}% confidence. "
            f"Signals were mixed across fundamentals ({fundamental_score:+d}), market momentum ({market_score:+d}), "
            f"and news flow ({news_score:+d})."
        )

        what_would_change_view = [
            "A sustained trend reversal versus the 50-day moving average.",
            "Material changes in next quarterly revenue or net-income trajectory.",
            "High-impact regulatory or litigation outcomes affecting core business lines.",
        ]

        section_citations = {
            "executive_summary": self._take_citations(filings, news, market, count=3),
            "business_overview": [c.citation_id for c in filings.citations[:2]],
            "key_financial_highlights": [c.citation_id for c in filings.citations[:2]] + [market.citations[0].citation_id],
            "filing_summary": [c.citation_id for c in filings.citations[:2]],
            "news_summary": [c.citation_id for c in news.citations[:3]],
            "price_insights": [market.citations[0].citation_id],
            "risks": [c.citation_id for c in filings.citations[1:3]] + [c.citation_id for c in news.citations[:2]],
            "catalysts": [c.citation_id for c in news.citations[:3]] + [market.citations[0].citation_id],
            "bull_case": [c.citation_id for c in filings.citations[:2]] + [market.citations[0].citation_id],
            "bear_case": [c.citation_id for c in filings.citations[1:3]] + [c.citation_id for c in news.citations[:2]],
            "recommendation": self._take_citations(filings, news, market, count=4),
            "what_would_change_view": self._take_citations(filings, news, market, count=3),
        }

        if self.llm_provider.is_available:
            llm_blurb = self.llm_provider.generate(
                prompt=(
                    "Write one short sentence that summarizes the investment posture for "
                    f"{ticker.upper()} using recommendation {recommendation}."
                ),
                system_prompt="You are a concise equity research assistant.",
            )
            executive_summary = f"{executive_summary} {llm_blurb}"

        return DecisionAgentOutput(
            executive_summary=executive_summary,
            business_overview=business_overview,
            key_financial_highlights=key_financial_highlights,
            risks=risks,
            catalysts=catalysts,
            bull_case=bull_case,
            bear_case=bear_case,
            recommendation=recommendation,
            confidence=confidence,
            what_would_change_view=what_would_change_view,
            section_citations=section_citations,
        )

    def _score_fundamentals(self, filings: FilingsAgentOutput) -> int:
        score = 0
        if filings.fundamentals.revenue is not None and filings.fundamentals.revenue > 0:
            score += 1
        if filings.fundamentals.net_income is not None:
            score += 1 if filings.fundamentals.net_income > 0 else -1
        if filings.fundamentals.eps is not None:
            score += 1 if filings.fundamentals.eps > 0 else -1
        return max(-2, min(2, score))

    def _score_market(self, market: MarketAgentOutput) -> int:
        score = 0
        if market.price_insights.month_return_pct > 0:
            score += 1
        if market.price_insights.trend == "Uptrend":
            score += 1
        elif market.price_insights.trend == "Downtrend":
            score -= 1
        if market.price_insights.rolling_volatility_pct > 45:
            score -= 1
        return max(-2, min(2, score))

    def _score_news(self, news: NewsAgentOutput) -> int:
        counts = Counter()
        for topic in news.news_topics:
            text = " ".join([topic.topic, topic.summary, " ".join(topic.headlines)]).lower()
            if any(term in text for term in self.POSITIVE_TERMS):
                counts["positive"] += 1
            if any(term in text for term in self.NEGATIVE_TERMS):
                counts["negative"] += 1
        return counts["positive"] - counts["negative"]

    def _compose_business_overview(self, filings: FilingsAgentOutput, business_chunks: list[str]) -> str:
        if business_chunks:
            return (
                "Company disclosures indicate the following business context: "
                f"{business_chunks[0][:500]}"
            )
        if filings.important_sections:
            first_section = next(iter(filings.important_sections.values()))
            return f"Core business context from filings: {first_section[:500]}"
        return "Business overview is limited due to missing filing text."

    def _build_financial_highlights(self, filings: FilingsAgentOutput, market: MarketAgentOutput) -> list[str]:
        highlights = []
        if filings.fundamentals.revenue is not None:
            highlights.append(f"Latest reported revenue: ${filings.fundamentals.revenue:,.0f}.")
        if filings.fundamentals.net_income is not None:
            highlights.append(f"Latest reported net income: ${filings.fundamentals.net_income:,.0f}.")
        if filings.fundamentals.eps is not None:
            highlights.append(f"Latest reported EPS: {filings.fundamentals.eps:.2f}.")
        highlights.append(f"1-week return: {market.price_insights.week_return_pct:.2f}%.")
        highlights.append(f"1-month return: {market.price_insights.month_return_pct:.2f}%.")
        return highlights

    def _build_risks(self, news: NewsAgentOutput, risk_chunks: list[str]) -> list[str]:
        risks = []
        if risk_chunks:
            risks.append(f"Filing risk disclosure highlights: {risk_chunks[0][:220]}")
        else:
            risks.append("Filing text points to execution and market-cycle sensitivity.")

        for topic in news.news_topics:
            lowered = topic.topic.lower()
            if "legal" in lowered or "regulation" in lowered:
                risks.append(f"News flow includes potential legal/regulatory overhang: {topic.topic}.")
                break

        if not risks:
            risks.append("No specific high-severity risks were detected in the latest data pull.")
        return risks[:4]

    def _build_catalysts(self, news: NewsAgentOutput, market: MarketAgentOutput) -> list[str]:
        catalysts = []
        if market.price_insights.trend == "Uptrend":
            catalysts.append("Momentum remains constructive with price above key moving averages.")
        for topic in news.news_topics:
            lowered = topic.topic.lower()
            if "innovation" in lowered or "partnership" in lowered or "earnings" in lowered:
                catalysts.append(f"Potential catalyst from headline flow: {topic.topic}.")
        if not catalysts:
            catalysts.append("Catalysts remain unclear until next earnings and guidance update.")
        return catalysts[:4]

    def _build_bull_case(self, filings: FilingsAgentOutput, market: MarketAgentOutput, news: NewsAgentOutput) -> list[str]:
        bull = [
            "Core business appears resilient based on latest filing narrative.",
            f"Technical backdrop: {market.price_insights.trend} with 1M return {market.price_insights.month_return_pct:.2f}%.",
        ]
        if any("Earnings" in t.topic for t in news.news_topics):
            bull.append("Earnings-related coverage can support multiple expansion if guidance improves.")
        if filings.fundamentals.net_income and filings.fundamentals.net_income > 0:
            bull.append("Positive net income supports capital flexibility.")
        return bull[:4]

    def _build_bear_case(self, market: MarketAgentOutput, news: NewsAgentOutput) -> list[str]:
        bear = [
            "Filing disclosures mention operational and macro uncertainties.",
            f"Volatility sits at {market.price_insights.rolling_volatility_pct:.2f}%, which can pressure position sizing.",
        ]
        if market.price_insights.trend == "Downtrend":
            bear.append("Downtrend technical structure raises risk of further de-rating.")
        if any("Legal" in t.topic or "Regulation" in t.topic for t in news.news_topics):
            bear.append("Regulatory or legal headlines may create headline risk and valuation pressure.")
        return bear[:4]

    def _take_citations(self, filings: FilingsAgentOutput, news: NewsAgentOutput, market: MarketAgentOutput, count: int) -> list[str]:
        ids = [c.citation_id for c in filings.citations + news.citations + market.citations]
        return ids[:count]
