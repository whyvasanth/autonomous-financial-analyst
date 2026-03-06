from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Autonomous Financial Analyst API"
    app_env: str = "dev"
    log_level: str = "INFO"

    storage_dir: Path = Path(__file__).resolve().parents[1] / "data" / "reports"

    sec_user_agent: str = Field(
        default="AutonomousFinancialAnalyst/1.0 (email@example.com)",
        description="SEC requires a descriptive user-agent for API access.",
    )
    request_timeout_sec: int = 20

    llm_provider: str = "mock"
    openai_api_key: str | None = None
    groq_api_key: str | None = None

    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    chunk_size: int = 220
    chunk_overlap: int = 40

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
