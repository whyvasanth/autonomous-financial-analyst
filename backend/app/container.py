from __future__ import annotations

from app.agents.decision_agent import DecisionAgent
from app.agents.filings_agent import FilingsAgent
from app.agents.market_agent import MarketAgent
from app.agents.news_agent import NewsAgent
from app.agents.verifier_agent import VerifierAgent
from app.config import get_settings
from app.services.analysis_orchestrator import AnalysisOrchestrator
from app.services.gdelt_service import GDELTService
from app.services.llm_provider import create_llm_provider
from app.services.market_service import MarketService
from app.services.sec_service import SECService
from app.storage.local_storage import LocalReportStorage
from app.storage.run_registry import RunRegistry
from app.utils.logging_config import setup_logging

settings = get_settings()
setup_logging(settings.log_level)

storage = LocalReportStorage(settings.storage_dir)
run_registry = RunRegistry()

sec_service = SECService(user_agent=settings.sec_user_agent, timeout_sec=settings.request_timeout_sec)
gdelt_service = GDELTService(timeout_sec=settings.request_timeout_sec)
market_service = MarketService()
llm_provider = create_llm_provider(settings)

filings_agent = FilingsAgent(sec_service)
news_agent = NewsAgent(gdelt_service)
market_agent = MarketAgent(market_service)
decision_agent = DecisionAgent(llm_provider)
verifier_agent = VerifierAgent()

orchestrator = AnalysisOrchestrator(
    settings=settings,
    filings_agent=filings_agent,
    news_agent=news_agent,
    market_agent=market_agent,
    decision_agent=decision_agent,
    verifier_agent=verifier_agent,
    storage=storage,
    run_registry=run_registry,
)
