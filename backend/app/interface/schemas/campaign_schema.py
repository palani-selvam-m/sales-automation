"""Pydantic request/response schemas for campaigns."""
from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ICPFilterIn(BaseModel):
    industries: list[str] = Field(default_factory=list)
    locations: list[str] = Field(default_factory=list)
    employee_ranges: list[str] = Field(default_factory=list, examples=[["51,200", "201,500"]])
    seniorities: list[str] = Field(default_factory=list, examples=[["director", "vp", "c_suite"]])
    titles: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    per_page: int = 25
    max_pages: int = 4


class FirmographicRulesIn(BaseModel):
    min_revenue: float | None = None
    max_revenue: float | None = None
    min_headcount: int | None = None
    max_headcount: int | None = None
    allowed_industries: list[str] = Field(default_factory=list)
    allowed_locations: list[str] = Field(default_factory=list)
    competitor_domains: list[str] = Field(default_factory=list)
    existing_customer_domains: list[str] = Field(default_factory=list)
    require_reachable_contact: bool = False


class ScoringWeightsIn(BaseModel):
    firmographic: int = 25
    reachability: int = 15
    business_fit: int = 40
    intent: int = 20


class CriteriaIn(BaseModel):
    rules: FirmographicRulesIn = Field(default_factory=FirmographicRulesIn)
    weights: ScoringWeightsIn = Field(default_factory=ScoringWeightsIn)
    icp_description: str = ""
    reference_case_study: str = ""


class CampaignCreate(BaseModel):
    name: str
    icp_filter: ICPFilterIn
    criteria: CriteriaIn = Field(default_factory=CriteriaIn)


class CampaignOut(BaseModel):
    id: UUID
    name: str
    status: str
    error: str | None = None
    total_leads: int
    prefiltered_leads: int
    analyzed_leads: int
    qualified_leads: int
    review_leads: int
    rejected_leads: int
    created_at: datetime | None = None
    updated_at: datetime | None = None
