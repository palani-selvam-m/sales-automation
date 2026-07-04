from app.core.config import settings
from app.domain.entities.lead import Lead, LeadSource
from app.domain.interfaces.services.website_fetch_port import WebsiteContent
from app.domain.value_objects.icp_filter import ICPFilter
from app.infrastructure.integrations.websearch.websearch_lead_source_service import (
    WebSearchLeadSourceService,
)


class _FakeExa:
    def __init__(self, results):
        self._results = results

    async def search(self, query, num_results=10):
        return {"results": self._results}


class _FakeTavily:
    def __init__(self, results):
        self._results = results

    async def search(self, query, max_results=10):
        return {"results": self._results}


class _FakeWebsiteService:
    def __init__(self, content: WebsiteContent):
        self._content = content

    async def fetch(self, url):
        return self._content


async def test_search_dedupes_across_providers_by_domain():
    exa = _FakeExa(
        [{"url": "https://www.acme.com/about", "title": "Acme Corp", "text": "logistics co"}]
    )
    tavily = _FakeTavily(
        [{"url": "https://acme.com", "title": "Acme Corp | Home", "content": "another snippet"}]
    )
    service = WebSearchLeadSourceService(exa=exa, tavily=tavily)

    icp = ICPFilter(query_hint="freight companies")
    leads = await service.search(icp)

    assert len(leads) == 1
    lead = leads[0]
    assert lead.domain == "acme.com"
    assert lead.source == LeadSource.WEBSEARCH
    assert lead.company_name == "Acme Corp"
    assert len(lead.raw_context["websearch_snippets"]) == 2


async def test_search_returns_empty_when_no_providers_configured(monkeypatch):
    monkeypatch.setattr(settings, "exa_api_key", "")
    monkeypatch.setattr(settings, "tavily_api_key", "")
    service = WebSearchLeadSourceService(exa=None, tavily=None)
    leads = await service.search(ICPFilter(query_hint="freight companies"))
    assert leads == []


async def test_enrich_extracts_contacts_from_prefetched_site():
    content = WebsiteContent(
        url="https://acme.com", text="Contact us at sales@acme.com", ok=True
    )
    service = WebSearchLeadSourceService(
        exa=None, tavily=None, website_service=_FakeWebsiteService(content)
    )
    lead = Lead(
        company_name="Acme",
        domain="acme.com",
        website_url="https://acme.com",
        source=LeadSource.WEBSEARCH,
    )

    enriched = await service.enrich(lead)

    assert enriched.raw_context["prefetched_website"]["text"] == "Contact us at sales@acme.com"
    assert len(enriched.contacts) == 1
    assert enriched.contacts[0].email == "sales@acme.com"
    assert enriched.reachable_contacts
