from __future__ import annotations

import logging
import math

import pandas as pd

from app.schemas.agent_outputs import MarketAgentOutput
from app.schemas.common import Citation, PriceInsights, PricePoint, RAGDocument
from app.services.market_service import MarketService

logger = logging.getLogger(__name__)


class MarketAgent:
    def __init__(self, market_service: MarketService) -> None:
        self.market_service = market_service

    def analyze(self, ticker: str) -> MarketAgentOutput:
        try:
            prices = self.market_service.fetch_price_history(ticker=ticker)
            closes = pd.to_numeric(prices["Close"], errors="coerce").dropna()
            if closes.empty:
                raise ValueError("No close prices available")

            daily_returns = closes.pct_change().dropna()

            current_price = float(closes.iloc[-1])
            week_return = self._window_return(closes, 5)
            month_return = self._window_return(closes, 21)
            avg_daily_return = float(daily_returns.mean() * 100) if not daily_returns.empty else 0.0
            rolling_vol = float(daily_returns.rolling(20).std().iloc[-1] * math.sqrt(252) * 100)
            if math.isnan(rolling_vol):
                rolling_vol = 0.0

            sma20 = float(closes.rolling(20).mean().iloc[-1])
            sma50 = float(closes.rolling(50).mean().iloc[-1])
            trend = self._trend_label(current_price=current_price, sma20=sma20, sma50=sma50)

            series = [
                PricePoint(date=str(idx.date()), close=float(val))
                for idx, val in closes.tail(120).items()
            ]

            insights = PriceInsights(
                current_price=round(current_price, 2),
                week_return_pct=round(week_return, 2),
                month_return_pct=round(month_return, 2),
                avg_daily_return_pct=round(avg_daily_return, 4),
                rolling_volatility_pct=round(rolling_vol, 2),
                sma_20=round(sma20, 2),
                sma_50=round(sma50, 2),
                trend=trend,
                series=series,
            )

            summary = (
                f"{ticker.upper()} trades at ${insights.current_price:.2f}, "
                f"with 1W return {insights.week_return_pct:.2f}% and 1M return {insights.month_return_pct:.2f}%. "
                f"Trend is {trend.lower()}."
            )

            citation = Citation(
                citation_id="M1",
                source_title=f"Yahoo Finance historical prices for {ticker.upper()}",
                source_url=f"https://finance.yahoo.com/quote/{ticker.upper()}/history",
                source_type="market",
                snippet=summary,
                section="Price Action",
            )
            document = RAGDocument(
                id="market-1",
                text=summary,
                source_type="market",
                source_title=citation.source_title,
                source_url=citation.source_url,
                section="Price Action",
            )

            return MarketAgentOutput(
                price_insights=insights,
                market_summary=summary,
                documents=[document],
                citations=[citation],
            )

        except Exception as exc:
            logger.warning("Market agent fallback activated for %s: %s", ticker, exc)
            return self._fallback(ticker)

    def _window_return(self, closes: pd.Series, days: int) -> float:
        if len(closes) <= days:
            return 0.0
        start = float(closes.iloc[-(days + 1)])
        end = float(closes.iloc[-1])
        if start == 0:
            return 0.0
        return (end / start - 1) * 100

    def _trend_label(self, current_price: float, sma20: float, sma50: float) -> str:
        if current_price > sma20 > sma50:
            return "Uptrend"
        if current_price < sma20 < sma50:
            return "Downtrend"
        return "Mixed"

    def _fallback(self, ticker: str) -> MarketAgentOutput:
        insights = PriceInsights(
            current_price=100.0,
            week_return_pct=0.5,
            month_return_pct=1.2,
            avg_daily_return_pct=0.04,
            rolling_volatility_pct=22.0,
            sma_20=99.5,
            sma_50=98.0,
            trend="Mixed",
            series=[
                PricePoint(date="2026-02-27", close=99.0),
                PricePoint(date="2026-03-02", close=100.2),
                PricePoint(date="2026-03-03", close=100.8),
                PricePoint(date="2026-03-04", close=100.4),
                PricePoint(date="2026-03-05", close=100.0),
            ],
        )
        summary = f"Fallback market data used for {ticker.upper()} due to unavailable yfinance response."
        citation = Citation(
            citation_id="MMOCK1",
            source_title=f"Fallback market snapshot for {ticker.upper()}",
            source_url="https://finance.yahoo.com/",
            source_type="market",
            snippet=summary,
            section="Price Action",
        )
        document = RAGDocument(
            id="market-mock-1",
            text=summary,
            source_type="market",
            source_title=citation.source_title,
            source_url=citation.source_url,
            section="Price Action",
        )
        return MarketAgentOutput(
            price_insights=insights,
            market_summary=summary,
            documents=[document],
            citations=[citation],
        )
