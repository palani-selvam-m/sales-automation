"""Picks which stage-1 fetch job to enqueue based on configured API keys.

Apollo takes priority when its key is present; otherwise we fall back to the
Exa/Tavily web-search source. Never call a provider whose key is missing.
"""
from __future__ import annotations

from app.core.config import settings
from app.core.exceptions import ValidationError

APOLLO_JOB = "fetch_apollo_leads"
WEBSEARCH_JOB = "fetch_websearch_leads"


def resolve_source_job() -> str:
    if settings.apollo_api_key and not settings.disable_apollo:
        return APOLLO_JOB
    if settings.exa_api_key or settings.tavily_api_key:
        return WEBSEARCH_JOB
    if settings.disable_apollo:
        raise ValidationError(
            "Apollo is disabled (DISABLE_APOLLO=true) and no EXA_API_KEY / "
            "TAVILY_API_KEY is set — no lead source available."
        )
    raise ValidationError(
        "No lead source configured — set APOLLO_API_KEY, or EXA_API_KEY / "
        "TAVILY_API_KEY for the web-search fallback."
    )
