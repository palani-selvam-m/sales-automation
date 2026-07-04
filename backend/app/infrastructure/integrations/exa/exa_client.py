"""Thin async HTTP wrapper around the Exa search API.

Only knows how to make authenticated requests and return JSON. No domain
knowledge — mapping to Lead entities happens in websearch_lead_source_service.
"""
from __future__ import annotations

from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import ExaError
from app.core.logging import get_logger

logger = get_logger(__name__)


class ExaClient:
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self._api_key = api_key or settings.exa_api_key
        self._base_url = (base_url or settings.exa_base_url).rstrip("/")
        self._timeout = timeout

    def _headers(self) -> dict[str, str]:
        return {"Content-Type": "application/json", "x-api-key": self._api_key}

    async def search(self, query: str, num_results: int = 10) -> dict[str, Any]:
        """POST /search — company/web results for a natural-language query."""
        url = f"{self._base_url}/search"
        payload = {
            "query": query,
            "numResults": num_results,
            "type": "auto",
            "contents": {"text": False, "highlights": False},
        }
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                resp = await client.post(url, json=payload, headers=self._headers())
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                logger.error(
                    "Exa search -> %s: %s", exc.response.status_code, exc.response.text[:300]
                )
                raise ExaError(f"Exa returned {exc.response.status_code}") from exc
            except httpx.HTTPError as exc:
                raise ExaError(f"Exa request failed: {exc}") from exc
            return resp.json()
