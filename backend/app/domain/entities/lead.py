"""Lead entity — a company sourced from Apollo, moving through the pipeline."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from uuid import UUID

from app.domain.entities.contact import Contact
from app.domain.value_objects.normalized_domain import normalize_domain


class LeadStage(str, Enum):
    RAW = "raw"                 # freshly pulled from the lead source
    PREFILTERED = "prefiltered" # passed the cheap rule gate
    REJECTED_RULE = "rejected_rule"  # failed the rule gate (never analyzed)
    ANALYZED = "analyzed"       # AI analyst has scored it
    EXPORTED = "exported"


class LeadSource(str, Enum):
    APOLLO = "apollo"
    WEBSEARCH = "websearch"


@dataclass(slots=True)
class Lead:
    company_name: str
    domain: str | None = None
    website_url: str | None = None
    revenue: float | None = None
    headcount: int | None = None
    industry: str | None = None
    location: str | None = None
    founded_year: int | None = None
    apollo_organization_id: str | None = None
    source: LeadSource = LeadSource.APOLLO
    stage: LeadStage = LeadStage.RAW
    prefilter_reason: str | None = None       # why it was rejected at the rule gate
    raw_context: dict = field(default_factory=dict)  # raw source payload (Apollo org / websearch)
    contacts: list[Contact] = field(default_factory=list)
    id: UUID | None = None
    campaign_id: UUID | None = None

    @property
    def normalized_domain(self) -> str | None:
        return normalize_domain(self.domain or self.website_url)

    @property
    def reachable_contacts(self) -> list[Contact]:
        return [c for c in self.contacts if c.is_reachable]

    @property
    def has_decision_maker(self) -> bool:
        return any(c.is_decision_maker and c.is_reachable for c in self.contacts)
