from __future__ import annotations

import json
from pathlib import Path

from app.schemas.report import HistoryItem, InvestmentReport, SourcesResponse


class LocalReportStorage:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _report_path(self, run_id: str) -> Path:
        return self.base_dir / f"{run_id}.json"

    def save_report(self, report: InvestmentReport) -> None:
        path = self._report_path(report.run_id)
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")

    def load_report(self, run_id: str) -> InvestmentReport | None:
        path = self._report_path(run_id)
        if not path.exists():
            return None
        payload = json.loads(path.read_text(encoding="utf-8"))
        return InvestmentReport.model_validate(payload)

    def list_history(self, limit: int = 100) -> list[HistoryItem]:
        reports: list[HistoryItem] = []
        files = sorted(self.base_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        for file in files[:limit]:
            payload = json.loads(file.read_text(encoding="utf-8"))
            report = InvestmentReport.model_validate(payload)
            reports.append(
                HistoryItem(
                    run_id=report.run_id,
                    ticker=report.ticker,
                    company_name=report.company_name,
                    created_at=report.created_at,
                    recommendation=report.recommendation,
                    confidence=report.confidence,
                )
            )
        return reports

    def load_sources(self, run_id: str) -> SourcesResponse | None:
        report = self.load_report(run_id)
        if report is None:
            return None
        return SourcesResponse(run_id=run_id, citations=report.citations, raw_sources=report.raw_sources)
