from __future__ import annotations

import logging

from app.agents.decision_agent import DecisionAgent
from app.agents.filings_agent import FilingsAgent
from app.agents.market_agent import MarketAgent
from app.agents.news_agent import NewsAgent
from app.agents.rag_agent import RAGAgent
from app.agents.verifier_agent import VerifierAgent
from app.config import Settings
from app.schemas.common import VerifierStatus
from app.schemas.report import InvestmentReport
from app.storage.local_storage import LocalReportStorage
from app.storage.run_registry import RunRegistry
from app.utils.ids import utc_now_iso

logger = logging.getLogger(__name__)


class AnalysisOrchestrator:
    def __init__(
        self,
        settings: Settings,
        filings_agent: FilingsAgent,
        news_agent: NewsAgent,
        market_agent: MarketAgent,
        decision_agent: DecisionAgent,
        verifier_agent: VerifierAgent,
        storage: LocalReportStorage,
        run_registry: RunRegistry,
    ) -> None:
        self.settings = settings
        self.filings_agent = filings_agent
        self.news_agent = news_agent
        self.market_agent = market_agent
        self.decision_agent = decision_agent
        self.verifier_agent = verifier_agent
        self.storage = storage
        self.run_registry = run_registry

    def run_analysis(self, run_id: str, ticker: str, days: int) -> None:
        logger.info("Starting analysis run %s for %s", run_id, ticker)
        self.run_registry.set_status(run_id, "running")

        try:
            filings_out = self.filings_agent.analyze(ticker)
            news_out = self.news_agent.analyze(ticker=ticker, company_name=filings_out.company_name, days=days)
            market_out = self.market_agent.analyze(ticker)

            rag_agent = RAGAgent(self.settings)
            all_docs = filings_out.documents + news_out.documents + market_out.documents
            rag_agent.build_index(all_docs)

            business_chunks = [
                result.document.text
                for result in rag_agent.retrieve("business model strategy competitive position", top_k=3)
            ]
            risk_chunks = [
                result.document.text
                for result in rag_agent.retrieve("key risks regulatory litigation demand slowdown", top_k=3)
            ]

            decision = self.decision_agent.analyze(
                ticker=ticker,
                filings=filings_out,
                news=news_out,
                market=market_out,
                business_chunks=business_chunks,
                risk_chunks=risk_chunks,
            )

            citations = self._dedupe_citations(filings_out.citations + news_out.citations + market_out.citations)
            raw_sources = self._dedupe_sources(all_docs)

            report = InvestmentReport(
                run_id=run_id,
                ticker=ticker.upper(),
                company_name=filings_out.company_name,
                created_at=utc_now_iso(),
                executive_summary=decision.executive_summary,
                business_overview=decision.business_overview,
                key_financial_highlights=decision.key_financial_highlights,
                fundamentals=filings_out.fundamentals,
                filing_summary=filings_out.filing_summary,
                news_summary=news_out.news_summary,
                news_topics=news_out.news_topics,
                price_insights=market_out.price_insights,
                risks=decision.risks,
                catalysts=decision.catalysts,
                bull_case=decision.bull_case,
                bear_case=decision.bear_case,
                recommendation=decision.recommendation,
                confidence=decision.confidence,
                what_would_change_view=decision.what_would_change_view,
                section_citations=decision.section_citations,
                citations=citations,
                raw_sources=raw_sources,
                verifier_status=VerifierStatus(passed=True, errors=[]),
            )

            verifier = self.verifier_agent.verify(report)
            report.verifier_status = VerifierStatus(passed=verifier.passed, errors=verifier.errors)

            self.storage.save_report(report)
            self.run_registry.set_status(run_id, "completed")
            logger.info("Completed analysis run %s", run_id)

        except Exception as exc:
            logger.exception("Analysis run %s failed", run_id)
            self.run_registry.set_status(run_id, "failed", str(exc))

    def _dedupe_citations(self, citations):
        seen = set()
        out = []
        for citation in citations:
            if citation.citation_id in seen:
                continue
            seen.add(citation.citation_id)
            out.append(citation)
        return out

    def _dedupe_sources(self, sources):
        seen = set()
        out = []
        for source in sources:
            if source.id in seen:
                continue
            seen.add(source.id)
            out.append(source)
        return out
