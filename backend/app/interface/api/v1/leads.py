"""Lead endpoints: list a campaign's leads, filterable by tier/stage."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.domain.entities.lead import Lead, LeadStage
from app.domain.interfaces.repositories.lead_repository import ILeadRepository
from app.domain.value_objects.qualification_tier import QualificationTier
from app.interface.dependencies import lead_repository
from app.interface.schemas.lead_schema import AnalysisOut, ContactOut, LeadOut

router = APIRouter(prefix="/campaigns/{campaign_id}/leads", tags=["leads"])


def _to_out(lead: Lead, analysis) -> LeadOut:
    return LeadOut(
        id=lead.id,
        company_name=lead.company_name,
        domain=lead.domain,
        website_url=lead.website_url,
        revenue=lead.revenue,
        headcount=lead.headcount,
        industry=lead.industry,
        location=lead.location,
        stage=lead.stage.value,
        prefilter_reason=lead.prefilter_reason,
        contacts=[
            ContactOut(
                name=c.name, title=c.title, email=c.email, phone=c.phone,
                linkedin_url=c.linkedin_url, seniority=c.seniority,
                email_verified=c.email_verified,
            )
            for c in lead.contacts
        ],
        analysis=(
            AnalysisOut(
                fit_score=analysis.fit_score,
                intent_score=analysis.intent_score,
                firmographic_score=analysis.firmographic_score,
                reachability_score=analysis.reachability_score,
                final_score=analysis.final_score,
                tier=analysis.tier.value,
                business_model=analysis.business_model,
                revenue_signal=analysis.revenue_signal,
                reasoning=analysis.reasoning,
                matched_criteria=analysis.matched_criteria,
                red_flags=analysis.red_flags,
            )
            if analysis
            else None
        ),
    )


@router.get("", response_model=list[LeadOut])
async def list_leads(
    campaign_id: UUID,
    tier: QualificationTier | None = Query(default=None),
    stage: LeadStage | None = Query(default=None),
    limit: int = 100,
    offset: int = 0,
    repo: ILeadRepository = Depends(lead_repository),
) -> list[LeadOut]:
    leads = await repo.list_by_campaign(
        campaign_id, stage=stage, tier=tier, limit=limit, offset=offset
    )
    out: list[LeadOut] = []
    for lead in leads:
        analysis = await repo.get_analysis(lead.id) if lead.id else None
        out.append(_to_out(lead, analysis))
    return out
