"""Thin async HTTP wrapper around the Tavily search API.

Only knows how to make authenticated requests and return JSON. No domain
knowledge — mapping to Lead entities happens in websearch_lead_source_service.
"""
from __future__ import annotations

from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import TavilyError
from app.core.logging import get_logger

logger = get_logger(__name__)


class TavilyClient:
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self._api_key = api_key or settings.tavily_api_key
        self._base_url = (base_url or settings.tavily_base_url).rstrip("/")
        self._timeout = timeout

    async def search(self, query: str, max_results: int = 10) -> dict[str, Any]:
        """POST /search — Tavily takes the API key in the request body, not a header."""
        url = f"{self._base_url}/search"
        payload = {
            "api_key": self._api_key,
            "query": query,
            "max_results": max_results,
            "search_depth": "basic",
        }
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                resp = await client.post(url, json=payload)
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                logger.error(
                    "Tavily search -> %s: %s", exc.response.status_code, exc.response.text[:300]
                )
                raise TavilyError(f"Tavily returned {exc.response.status_code}") from exc
            except httpx.HTTPError as exc:
                raise TavilyError(f"Tavily request failed: {exc}") from exc
            return resp.json()
