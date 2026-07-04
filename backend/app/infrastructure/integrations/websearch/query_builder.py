"""Builds natural-language search queries for Exa/Tavily from an ICPFilter.

Apollo's people-search params (tag ids, employee-range buckets, seniority
enums) don't translate to a text query, so this works off the free-text
`query_hint` (seeded from the campaign's icp_description) plus the
human-readable industries/locations/keywords fields instead.
"""
from __future__ import annotations

from app.domain.value_objects.icp_filter import ICPFilter

_MAX_QUERIES = 3


def build_search_queries(icp: ICPFilter) -> list[str]:
    base = icp.query_hint.strip()
    industries = icp.industries or [""]
    locations = icp.locations or [""]

    queries: list[str] = []
    for industry in industries:
        for location in locations:
            parts = [p for p in (base, "company", industry, location, *icp.keywords) if p]
            query = " ".join(parts).strip()
            if query and query not in queries:
                queries.append(query)
            if len(queries) >= _MAX_QUERIES:
                return queries
    return queries
