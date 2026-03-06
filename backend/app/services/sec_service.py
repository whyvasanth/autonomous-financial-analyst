from __future__ import annotations

import re
from functools import lru_cache

import requests
from bs4 import BeautifulSoup


class SECService:
    BASE_URL = "https://data.sec.gov"
    TICKER_URL = "https://www.sec.gov/files/company_tickers.json"

    def __init__(self, user_agent: str, timeout_sec: int = 20) -> None:
        self.timeout_sec = timeout_sec
        self.headers = {"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"}

    @lru_cache(maxsize=1)
    def load_ticker_map(self) -> dict[str, dict[str, str]]:
        response = requests.get(self.TICKER_URL, headers=self.headers, timeout=self.timeout_sec)
        response.raise_for_status()
        payload = response.json()

        mapping: dict[str, dict[str, str]] = {}
        for value in payload.values():
            ticker = str(value.get("ticker", "")).upper()
            if not ticker:
                continue
            mapping[ticker] = {
                "cik": str(value.get("cik_str", "")).zfill(10),
                "title": str(value.get("title", ticker)),
            }
        return mapping

    def resolve_ticker(self, ticker: str) -> dict[str, str]:
        mapping = self.load_ticker_map()
        if ticker.upper() not in mapping:
            raise ValueError(f"Ticker {ticker} not found in SEC map")
        return mapping[ticker.upper()]

    def get_latest_filings(self, cik: str, forms: tuple[str, ...] = ("10-K", "10-Q"), limit: int = 2) -> list[dict[str, str]]:
        url = f"{self.BASE_URL}/submissions/CIK{cik}.json"
        response = requests.get(url, headers=self.headers, timeout=self.timeout_sec)
        response.raise_for_status()
        payload = response.json()

        recent = payload.get("filings", {}).get("recent", {})
        filing_list: list[dict[str, str]] = []

        total = len(recent.get("form", []))
        for idx in range(total):
            form = str(recent.get("form", [""])[idx])
            if form not in forms:
                continue
            accession = str(recent.get("accessionNumber", [""])[idx]).replace("-", "")
            primary_doc = str(recent.get("primaryDocument", [""])[idx])
            filed = str(recent.get("filingDate", [""])[idx])
            filing_list.append(
                {
                    "form": form,
                    "accession": accession,
                    "primary_document": primary_doc,
                    "filed": filed,
                }
            )
            if len(filing_list) >= limit:
                break

        return filing_list

    def get_filing_text(self, cik: str, accession: str, primary_document: str) -> str:
        filing_url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession}/{primary_document}"
        response = requests.get(filing_url, headers=self.headers, timeout=self.timeout_sec)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        text = soup.get_text(separator=" ")
        return re.sub(r"\s+", " ", text).strip()

    def extract_key_sections(self, filing_text: str, form_type: str) -> dict[str, str]:
        targets_by_form = {
            "10-K": [
                "Item 1. Business",
                "Item 1A. Risk Factors",
                "Item 7. Management's Discussion and Analysis",
                "Item 8. Financial Statements",
            ],
            "10-Q": [
                "Item 1. Financial Statements",
                "Item 2. Management's Discussion and Analysis",
                "Item 3. Quantitative and Qualitative Disclosures About Market Risk",
            ],
        }
        targets = targets_by_form.get(form_type, targets_by_form["10-K"])

        compact = re.sub(r"\s+", " ", filing_text)
        sections: dict[str, str] = {}

        for target in targets:
            pattern = re.compile(
                rf"({re.escape(target)}.*?)(?=Item\s+\d+[A-Z]?\.|$)",
                flags=re.IGNORECASE,
            )
            match = pattern.search(compact)
            if match:
                excerpt = match.group(1).strip()[:2500]
                sections[target] = excerpt

        if not sections and compact:
            sections["Overview"] = compact[:2500]

        return sections

    def _extract_latest_fact(self, company_facts: dict, taxonomy: str, tag: str) -> tuple[float | None, str | None]:
        facts = (
            company_facts.get("facts", {})
            .get(taxonomy, {})
            .get(tag, {})
            .get("units", {})
        )
        if not facts:
            return None, None

        candidate_units = ["USD", "USD/shares", "shares", "pure"]
        records = []
        for unit in candidate_units:
            if unit in facts:
                records = facts[unit]
                break
        if not records:
            _, records = next(iter(facts.items()))

        filtered = [r for r in records if "val" in r and (r.get("form") in {"10-K", "10-Q", "8-K", None})]
        if not filtered:
            return None, None

        latest = sorted(filtered, key=lambda r: str(r.get("end", "")), reverse=True)[0]
        val = latest.get("val")
        end = latest.get("end")
        try:
            return float(val), str(end) if end else None
        except Exception:
            return None, str(end) if end else None

    def get_company_facts(self, cik: str) -> dict[str, float | str | None]:
        url = f"{self.BASE_URL}/api/xbrl/companyfacts/CIK{cik}.json"
        response = requests.get(url, headers=self.headers, timeout=self.timeout_sec)
        response.raise_for_status()
        payload = response.json()

        revenue_tags = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"]
        net_income_tags = ["NetIncomeLoss", "ProfitLoss"]
        eps_tags = ["EarningsPerShareBasic", "EarningsPerShareDiluted"]

        revenue, rev_period = None, None
        for tag in revenue_tags:
            revenue, rev_period = self._extract_latest_fact(payload, "us-gaap", tag)
            if revenue is not None:
                break

        net_income, ni_period = None, None
        for tag in net_income_tags:
            net_income, ni_period = self._extract_latest_fact(payload, "us-gaap", tag)
            if net_income is not None:
                break

        eps, eps_period = None, None
        for tag in eps_tags:
            eps, eps_period = self._extract_latest_fact(payload, "us-gaap", tag)
            if eps is not None:
                break

        period = rev_period or ni_period or eps_period

        return {
            "revenue": revenue,
            "net_income": net_income,
            "eps": eps,
            "period": period,
        }
