from __future__ import annotations

import logging

from app.schemas.agent_outputs import FilingsAgentOutput
from app.schemas.common import Citation, Fundamentals, RAGDocument
from app.services.sec_service import SECService

logger = logging.getLogger(__name__)


class FilingsAgent:
    def __init__(self, sec_service: SECService) -> None:
        self.sec_service = sec_service

    def analyze(self, ticker: str) -> FilingsAgentOutput:
        try:
            identity = self.sec_service.resolve_ticker(ticker)
            cik = identity["cik"]
            company_name = identity.get("title") or ticker.upper()

            filings = self.sec_service.get_latest_filings(cik=cik)
            facts = self.sec_service.get_company_facts(cik=cik)

            citations: list[Citation] = []
            documents: list[RAGDocument] = []
            important_sections: dict[str, str] = {}
            filing_notes: list[str] = []

            for i, filing in enumerate(filings, start=1):
                filing_url = (
                    f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/"
                    f"{filing['accession']}/{filing['primary_document']}"
                )
                text = self.sec_service.get_filing_text(
                    cik=cik,
                    accession=filing["accession"],
                    primary_document=filing["primary_document"],
                )
                sections = self.sec_service.extract_key_sections(text, filing["form"])

                for sec_idx, (section_name, section_text) in enumerate(sections.items(), start=1):
                    citation_id = f"F{i}{sec_idx}"
                    snippet = section_text[:350]
                    citations.append(
                        Citation(
                            citation_id=citation_id,
                            source_title=f"{company_name} {filing['form']} ({filing['filed']})",
                            source_url=filing_url,
                            source_type="filing",
                            snippet=snippet,
                            section=section_name,
                            date=filing["filed"],
                        )
                    )
                    documents.append(
                        RAGDocument(
                            id=f"filing-{i}-{sec_idx}",
                            text=section_text,
                            source_type="filing",
                            source_title=f"{company_name} {filing['form']} ({filing['filed']})",
                            source_url=filing_url,
                            section=section_name,
                            date=filing["filed"],
                        )
                    )
                    if section_name not in important_sections:
                        important_sections[section_name] = section_text[:900]

                filing_notes.append(f"Reviewed {filing['form']} filed on {filing['filed']}.")

            filing_summary = " ".join(filing_notes) if filing_notes else "No recent 10-K/10-Q filing was retrieved."
            fundamentals = Fundamentals(
                revenue=facts.get("revenue"),
                net_income=facts.get("net_income"),
                eps=facts.get("eps"),
                period=facts.get("period"),
            )

            if not citations:
                raise ValueError("No filing sections extracted")

            return FilingsAgentOutput(
                company_name=company_name,
                filing_summary=filing_summary,
                important_sections=important_sections,
                fundamentals=fundamentals,
                documents=documents,
                citations=citations,
            )

        except Exception as exc:
            logger.warning("Filings agent fallback activated for %s: %s", ticker, exc)
            return self._fallback(ticker)

    def _fallback(self, ticker: str) -> FilingsAgentOutput:
        company_name = f"{ticker.upper()} Corp"
        filing_url = "https://www.sec.gov/edgar/searchedgar/companysearch"
        text = (
            f"{company_name} operates in a competitive market. Management highlights long-term investment, "
            "cost controls, and disciplined capital allocation. Risk factors include macro softness and regulation."
        )
        citation = Citation(
            citation_id="FMOCK1",
            source_title=f"{company_name} fallback filing summary",
            source_url=filing_url,
            source_type="filing",
            snippet=text,
            section="Overview",
        )
        return FilingsAgentOutput(
            company_name=company_name,
            filing_summary="Used deterministic fallback filing summary due to missing SEC response.",
            important_sections={"Overview": text},
            fundamentals=Fundamentals(revenue=None, net_income=None, eps=None, period=None),
            documents=[
                RAGDocument(
                    id="filing-mock-1",
                    text=text,
                    source_type="filing",
                    source_title=f"{company_name} fallback filing summary",
                    source_url=filing_url,
                    section="Overview",
                )
            ],
            citations=[citation],
        )
