"""Thin async HTTP wrapper around the Apollo.io REST API.

Only knows how to make authenticated requests and return JSON. No domain
knowledge — mapping to Lead entities happens in apollo_filter_service.
"""
from __future__ import annotations

from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import ApolloError
from app.core.logging import get_logger

logger = get_logger(__name__)


class ApolloClient:
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self._api_key = api_key or settings.apollo_api_key
        self._base_url = (base_url or settings.apollo_base_url).rstrip("/")
        self._timeout = timeout

    def _headers(self) -> dict[str, str]:
        # Apollo accepts the API key via the X-Api-Key header.
        return {
            "Content-Type": "application/json",
            "Cache-Control": "no-cache",
            "X-Api-Key": self._api_key,
        }

    async def post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self._base_url}/{path.lstrip('/')}"
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                resp = await client.post(url, json=payload, headers=self._headers())
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                logger.error("Apollo %s -> %s: %s", path, exc.response.status_code, exc.response.text[:300])
                raise ApolloError(
                    f"Apollo returned {exc.response.status_code} for {path}"
                ) from exc
            except httpx.HTTPError as exc:
                raise ApolloError(f"Apollo request failed: {exc}") from exc
            return resp.json()

    async def search_people(self, params: dict[str, Any], page: int) -> dict[str, Any]:
        """POST /mixed_people/search — one page of results."""
        payload = {**params, "page": page}
        return await self.post("mixed_people/search", payload)

    async def enrich_organization(self, domain: str) -> dict[str, Any]:
        """POST /organizations/enrich — firmographics for one domain."""
        return await self.post("organizations/enrich", {"domain": domain})

    async def match_person(
        self, *, organization_name: str, domain: str | None = None
    ) -> dict[str, Any]:
        """POST /people/match — find a contact for a company we discovered."""
        payload: dict[str, Any] = {"organization_name": organization_name}
        if domain:
            payload["domain"] = domain
        return await self.post("people/match", payload)
