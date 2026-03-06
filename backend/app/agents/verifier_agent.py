from __future__ import annotations

from app.schemas.agent_outputs import VerifierOutput
from app.schemas.report import InvestmentReport


class VerifierAgent:
    REQUIRED_SECTIONS = [
        "executive_summary",
        "business_overview",
        "key_financial_highlights",
        "filing_summary",
        "news_summary",
        "price_insights",
        "risks",
        "catalysts",
        "bull_case",
        "bear_case",
        "recommendation",
    ]

    def verify(self, report: InvestmentReport) -> VerifierOutput:
        errors: list[str] = []

        citation_ids = {c.citation_id for c in report.citations}

        for section in self.REQUIRED_SECTIONS:
            section_ids = report.section_citations.get(section, [])
            if not section_ids:
                errors.append(f"Section '{section}' has no citation references.")
                continue
            missing = [cid for cid in section_ids if cid not in citation_ids]
            if missing:
                errors.append(f"Section '{section}' references unknown citations: {missing}")

        if report.fundamentals.revenue is not None and not report.section_citations.get("key_financial_highlights"):
            errors.append("Fundamental numeric claims exist but are not citation-mapped.")

        if report.price_insights.current_price <= 0:
            errors.append("Invalid market metric: current_price must be positive.")

        try:
            InvestmentReport.model_validate(report.model_dump())
        except Exception as exc:
            errors.append(f"Schema validation failed: {exc}")

        return VerifierOutput(passed=not errors, errors=errors)
