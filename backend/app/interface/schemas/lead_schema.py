"""Pydantic response schemas for leads + analyses."""
from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class ContactOut(BaseModel):
    name: str
    title: str | None = None
    email: str | None = None
    phone: str | None = None
    linkedin_url: str | None = None
    seniority: str | None = None
    email_verified: bool = False


class AnalysisOut(BaseModel):
    fit_score: float
    intent_score: float
    firmographic_score: float
    reachability_score: float
    final_score: float
    tier: str
    business_model: str | None = None
    revenue_signal: str | None = None
    reasoning: str = ""
    matched_criteria: list[str] = []
    red_flags: list[str] = []


class LeadOut(BaseModel):
    id: UUID
    company_name: str
    domain: str | None = None
    website_url: str | None = None
    revenue: float | None = None
    headcount: int | None = None
    industry: str | None = None
    location: str | None = None
    stage: str
    prefilter_reason: str | None = None
    contacts: list[ContactOut] = []
    analysis: AnalysisOut | None = None
