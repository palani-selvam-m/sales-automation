"""Fetch a company's homepage + key subpages and extract clean text.

Implements IWebsiteFetchService. This replaces the analyst opening a browser
and skimming the site. We fetch a small, fixed set of high-signal pages
(home, about, products/services) and concatenate their main-content text.
"""
from __future__ import annotations

import asyncio

import httpx
import trafilatura

from app.core.config import settings
from app.core.logging import get_logger
from app.domain.interfaces.services.website_fetch_port import (
    IWebsiteFetchService,
    WebsiteContent,
)
from app.domain.value_objects.normalized_domain import normalize_domain

logger = get_logger(__name__)

# Relative paths we try in addition to the homepage.
_CANDIDATE_PATHS = ["", "/about", "/about-us", "/products", "/services", "/solutions"]
_MAX_PAGES = 4
_MAX_CHARS = 12_000  # cap text handed to the analyst to control token cost


class WebsiteFetchService(IWebsiteFetchService):
    def __init__(self, timeout: int | None = None) -> None:
        self._timeout = timeout or settings.fetch_timeout_seconds
        self._headers = {"User-Agent": settings.http_user_agent}

    def _base_url(self, url: str) -> str | None:
        domain = normalize_domain(url)
        return f"https://{domain}" if domain else None

    async def _fetch_one(self, client: httpx.AsyncClient, url: str) -> str | None:
        try:
            resp = await client.get(url, follow_redirects=True)
            if resp.status_code != 200 or "text/html" not in resp.headers.get(
                "content-type", ""
            ):
                return None
            extracted = trafilatura.extract(
                resp.text, include_comments=False, include_tables=False
            )
            return extracted
        except httpx.HTTPError as exc:
            logger.debug("Fetch failed for %s: %s", url, exc)
            return None

    async def fetch(self, url: str) -> WebsiteContent:
        base = self._base_url(url)
        if not base:
            return WebsiteContent(url=url, text="", ok=False, error="No resolvable domain")

        fetched_pages: list[str] = []
        texts: list[str] = []
        async with httpx.AsyncClient(
            timeout=self._timeout, headers=self._headers
        ) as client:
            for path in _CANDIDATE_PATHS:
                if len(fetched_pages) >= _MAX_PAGES:
                    break
                page_url = base + path
                text = await self._fetch_one(client, page_url)
                if text:
                    fetched_pages.append(page_url)
                    texts.append(f"# {page_url}\n{text}")
                await asyncio.sleep(0.3)  # politeness between requests

        combined = "\n\n".join(texts)[:_MAX_CHARS]
        if not combined:
            return WebsiteContent(
                url=base, text="", pages_fetched=[], ok=False,
                error="No extractable content",
            )
        return WebsiteContent(
            url=base, text=combined, pages_fetched=fetched_pages, ok=True
        )
