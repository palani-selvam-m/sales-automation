"""Apollo-backed implementation of ILeadSourceService.

Runs paginated people search, groups the returned people by their
organization, and produces one Lead per company with its contacts attached.
"""
from __future__ import annotations

from typing import Any

from app.core.logging import get_logger
from app.domain.entities.contact import Contact
from app.domain.entities.lead import Lead
from app.domain.interfaces.services.lead_source_port import ILeadSourceService
from app.domain.value_objects.icp_filter import ICPFilter
from app.domain.value_objects.normalized_domain import normalize_domain
from app.infrastructure.integrations.apollo.apollo_client import ApolloClient

logger = get_logger(__name__)


def _org_of(person: dict[str, Any]) -> dict[str, Any]:
    return person.get("organization") or {}


def _person_to_contact(person: dict[str, Any]) -> Contact:
    return Contact(
        name=person.get("name") or f"{person.get('first_name', '')} {person.get('last_name', '')}".strip(),
        title=person.get("title"),
        email=person.get("email"),
        phone=(person.get("phone_numbers") or [{}])[0].get("raw_number")
        if person.get("phone_numbers")
        else None,
        linkedin_url=person.get("linkedin_url"),
        seniority=person.get("seniority"),
        email_verified=(person.get("email_status") == "verified"),
    )


def _org_to_lead(org: dict[str, Any]) -> Lead:
    domain = normalize_domain(org.get("primary_domain") or org.get("website_url"))
    return Lead(
        company_name=org.get("name") or "Unknown",
        domain=domain,
        website_url=org.get("website_url"),
        revenue=org.get("annual_revenue") or org.get("estimated_annual_revenue"),
        headcount=org.get("estimated_num_employees"),
        industry=org.get("industry"),
        location=", ".join(
            filter(None, [org.get("city"), org.get("state"), org.get("country")])
        )
        or None,
        founded_year=org.get("founded_year"),
        apollo_organization_id=org.get("id"),
        raw_context={"apollo_organization": org},
    )


class ApolloFilterService(ILeadSourceService):
    def __init__(self, client: ApolloClient | None = None) -> None:
        self._client = client or ApolloClient()

    async def search(self, icp: ICPFilter) -> list[Lead]:
        params = icp.to_apollo_params()
        by_org: dict[str, Lead] = {}

        for page in range(1, icp.max_pages + 1):
            data = await self._client.search_people(params, page=page)
            people = data.get("people") or data.get("contacts") or []
            if not people:
                break
            for person in people:
                org = _org_of(person)
                if not org:
                    continue
                key = org.get("id") or normalize_domain(org.get("primary_domain")) or org.get("name")
                if key is None:
                    continue
                lead = by_org.get(key)
                if lead is None:
                    lead = _org_to_lead(org)
                    by_org[key] = lead
                lead.contacts.append(_person_to_contact(person))

            pagination = data.get("pagination") or {}
            if page >= pagination.get("total_pages", page):
                break

        leads = list(by_org.values())
        logger.info("Apollo search yielded %d companies", len(leads))
        return leads

    async def enrich(self, lead: Lead) -> Lead:
        """Fill firmographics + a contact for a company we only have a name for."""
        domain = lead.normalized_domain
        if domain:
            data = await self._client.enrich_organization(domain)
            org = data.get("organization") or {}
            if org:
                enriched = _org_to_lead(org)
                lead.revenue = lead.revenue or enriched.revenue
                lead.headcount = lead.headcount or enriched.headcount
                lead.industry = lead.industry or enriched.industry
                lead.location = lead.location or enriched.location
                lead.founded_year = lead.founded_year or enriched.founded_year
                lead.apollo_organization_id = lead.apollo_organization_id or enriched.apollo_organization_id

        if not lead.reachable_contacts:
            match = await self._client.match_person(
                organization_name=lead.company_name, domain=domain
            )
            person = match.get("person")
            if person:
                lead.contacts.append(_person_to_contact(person))
        return lead
