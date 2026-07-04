"""Application settings loaded from environment variables."""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # Database / queue
    database_url: str = "postgresql+asyncpg://sales:sales@localhost:5432/sales_automation"
    redis_url: str = "redis://localhost:6379/0"

    # Apollo
    apollo_api_key: str = ""
    apollo_base_url: str = "https://api.apollo.io/v1"
    # Ignore Apollo even if its key is set, forcing the Exa/Tavily web-search
    # path instead. Lets the key/implementation stay in place while parked.
    disable_apollo: bool = False

    # Lead source fallback — web search (used only when apollo_api_key is unset)
    exa_api_key: str = ""
    exa_base_url: str = "https://api.exa.ai"
    tavily_api_key: str = ""
    tavily_base_url: str = "https://api.tavily.com"
    websearch_max_results: int = 40

    # AI analyst — OpenAI (active provider)
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"

    # AI analyst — Claude (legacy; kept for optional fallback, not wired in)
    anthropic_api_key: str = ""
    claude_model: str = "claude-opus-4-8"

    # Website fetch
    http_user_agent: str = "AMDLeadBot/1.0 (+contact@amdtelecom.com)"
    fetch_concurrency: int = 5
    fetch_timeout_seconds: int = 15

    # Qualification thresholds
    qualified_threshold: int = 75
    review_threshold: int = 50

    # Export
    export_dir: str = "./exports"

    # App
    log_level: str = "INFO"
    environment: str = "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
