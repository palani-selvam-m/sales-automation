from app.domain.value_objects.icp_filter import ICPFilter
from app.infrastructure.integrations.websearch.query_builder import build_search_queries


def test_builds_query_from_hint_and_industry_and_location():
    icp = ICPFilter(
        industries=["Logistics"],
        locations=["India"],
        keywords=["fleet management"],
        query_hint="mid-market freight companies",
    )
    queries = build_search_queries(icp)
    assert len(queries) == 1
    assert "mid-market freight companies" in queries[0]
    assert "Logistics" in queries[0]
    assert "India" in queries[0]
    assert "fleet management" in queries[0]


def test_caps_at_max_combinations():
    icp = ICPFilter(
        industries=["Logistics", "Fintech", "Retail", "Healthcare"],
        locations=["India", "US"],
        query_hint="companies",
    )
    queries = build_search_queries(icp)
    assert len(queries) <= 3


def test_falls_back_to_generic_query_when_nothing_configured():
    icp = ICPFilter()
    queries = build_search_queries(icp)
    assert queries == ["company"]


def test_dedupes_identical_queries():
    icp = ICPFilter(industries=["Logistics"], query_hint="freight companies")
    queries = build_search_queries(icp)
    assert len(queries) == len(set(queries))
