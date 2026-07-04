"""Exa/Tavily-backed implementation of ILeadSourceService.

Used only when APOLLO_API_KEY is unset (see lead_source_selector). Runs the
same search query against whichever of Exa/Tavily are configured, merges the
results by normalized domain, and produces one Lead per unique company —
without contacts or firmographics, since neither provider offers those.
enrich() fills the gap best-effort from the company's own website.
"""
from __future__ import annotations

import asyncio
from dataclasses import asdict
from typing import Any

from app.core.config import settings
from app.core.logging import get_logger
from app.domain.entities.lead import Lead, LeadSource
from app.domain.interfaces.services.lead_source_port import ILeadSourceService
from app.domain.value_objects.icp_filter import ICPFilter
from app.domain.value_objects.normalized_domain import normalize_domain
from app.infrastructure.integrations.exa.exa_client import ExaClient
from app.infrastructure.integrations.tavily.tavily_client import TavilyClient
from app.infrastructure.integrations.websearch.contact_extractor import extract_contacts
from app.infrastructure.integrations.websearch.query_builder import build_search_queries
from app.infrastructure.integrations.website.website_fetch_service import WebsiteFetchService

logger = get_logger(__name__)


def _exa_results(data: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {"url": r.get("url"), "title": r.get("title"), "snippet": r.get("text") or ""}
        for r in data.get("results", [])
        if r.get("url")
    ]


def _tavily_results(data: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {"url": r.get("url"), "title": r.get("title"), "snippet": r.get("content") or ""}
        for r in data.get("results", [])
        if r.get("url")
    ]


def _title_to_company_name(title: str | None, domain: str) -> str:
    if title:
        # Strip common "Title | Site Name" / "Title - Site Name" suffixes.
        return title.split(" | ")[0].split(" - ")[0].strip() or domain
    return domain


class WebSearchLeadSourceService(ILeadSourceService):
    def __init__(
        self,
        exa: ExaClient | None = None,
        tavily: TavilyClient | None = None,
        website_service: WebsiteFetchService | None = None,
    ) -> None:
        self._exa = exa or (ExaClient() if settings.exa_api_key else None)
        self._tavily = tavily or (TavilyClient() if settings.tavily_api_key else None)
        self._website_service = website_service or WebsiteFetchService()

    async def _search_one_query(self, query: str) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        calls = []
        if self._exa is not None:
            calls.append(("exa", self._exa.search(query, num_results=10)))
        if self._tavily is not None:
            calls.append(("tavily", self._tavily.search(query, max_results=10)))
        if not calls:
            return results

        responses = await asyncio.gather(
            *(coro for _, coro in calls), return_exceptions=True
        )
        for (provider, _), response in zip(calls, responses, strict=True):
            if isinstance(response, BaseException):
                logger.warning("%s search failed for %r: %s", provider, query, response)
                continue
            parser = _exa_results if provider == "exa" else _tavily_results
            results.extend(parser(response))
        return results

    async def search(self, icp: ICPFilter) -> list[Lead]:
        queries = build_search_queries(icp)
        if not queries:
            return []

        per_query = await asyncio.gather(*(self._search_one_query(q) for q in queries))

        by_domain: dict[str, Lead] = {}
        for raw_result in (r for batch in per_query for r in batch):
            domain = normalize_domain(raw_result["url"])
            if not domain:
                continue
            if domain in by_domain:
                by_domain[domain].raw_context.setdefault("websearch_snippets", []).append(
                    raw_result.get("snippet", "")
                )
                continue
            by_domain[domain] = Lead(
                company_name=_title_to_company_name(raw_result.get("title"), domain),
                domain=domain,
                website_url=raw_result["url"],
                source=LeadSource.WEBSEARCH,
                raw_context={
                    "websearch_result": raw_result,
                    "websearch_snippets": [raw_result.get("snippet", "")],
                },
            )
            if len(by_domain) >= settings.websearch_max_results:
                break

        leads = list(by_domain.values())
        logger.info("Web search yielded %d companies across %d queries", len(leads), len(queries))
        return leads

    async def enrich(self, lead: Lead) -> Lead:
        """Fetch the company site and best-effort extract contacts/location."""
        if not lead.website_url and not lead.domain:
            return lead

        content = await self._website_service.fetch(lead.website_url or lead.domain or "")
        lead.raw_context["prefetched_website"] = asdict(content)

        if content.ok and content.text:
            if not lead.reachable_contacts:
                lead.contacts.extend(extract_contacts(content.text))

        return lead
