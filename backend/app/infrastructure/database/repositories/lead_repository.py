"""SQLAlchemy implementation of ILeadRepository."""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.domain.entities.analysis import LeadAnalysis
from app.domain.entities.lead import Lead, LeadStage
from app.domain.interfaces.repositories.lead_repository import ILeadRepository
from app.domain.value_objects.qualification_tier import QualificationTier
from app.infrastructure.database.models.analysis_model import AnalysisModel
from app.infrastructure.database.models.lead_model import LeadModel
from app.infrastructure.database.repositories.mappers import (
    analysis_to_entity,
    analysis_to_model,
    contact_to_model,
    lead_to_entity,
    lead_to_model,
)


class SqlLeadRepository(ILeadRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def bulk_create(self, leads: list[Lead]) -> list[Lead]:
        models = [lead_to_model(lead) for lead in leads]
        self._session.add_all(models)
        await self._session.flush()
        for m in models:
            await self._session.refresh(m)
        return [lead_to_entity(m) for m in models]

    async def get(self, lead_id: UUID) -> Lead | None:
        model = await self._session.get(LeadModel, lead_id)
        return lead_to_entity(model) if model else None

    async def list_by_campaign(
        self,
        campaign_id: UUID,
        stage: LeadStage | None = None,
        tier: QualificationTier | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Lead]:
        stmt = select(LeadModel).where(LeadModel.campaign_id == campaign_id)
        if stage is not None:
            stmt = stmt.where(LeadModel.stage == stage.value)
        if tier is not None:
            stmt = stmt.join(AnalysisModel).where(AnalysisModel.tier == tier.value)
        stmt = stmt.limit(limit).offset(offset)
        result = await self._session.execute(stmt)
        return [lead_to_entity(m) for m in result.scalars().unique().all()]

    async def update(self, lead: Lead) -> Lead:
        if lead.id is None:
            raise NotFoundError("Cannot update a lead without an id")
        model = await self._session.get(LeadModel, lead.id)
        if model is None:
            raise NotFoundError(f"Lead {lead.id} not found")
        model.company_name = lead.company_name
        model.domain = lead.domain
        model.website_url = lead.website_url
        model.revenue = lead.revenue
        model.headcount = lead.headcount
        model.industry = lead.industry
        model.location = lead.location
        model.founded_year = lead.founded_year
        model.stage = lead.stage.value
        model.prefilter_reason = lead.prefilter_reason
        model.raw_context = lead.raw_context
        # Replace contacts if provided (enrichment may add them).
        if lead.contacts:
            model.contacts.clear()
            for c in lead.contacts:
                model.contacts.append(contact_to_model(c))
        await self._session.flush()
        await self._session.refresh(model)
        return lead_to_entity(model)

    async def save_analysis(self, analysis: LeadAnalysis) -> LeadAnalysis:
        existing = await self._session.execute(
            select(AnalysisModel).where(AnalysisModel.lead_id == analysis.lead_id)
        )
        model = existing.scalar_one_or_none()
        if model is None:
            model = analysis_to_model(analysis)
            self._session.add(model)
        else:
            fresh = analysis_to_model(analysis)
            for attr in (
                "fit_score", "intent_score", "firmographic_score", "reachability_score",
                "final_score", "tier", "business_model", "revenue_signal", "reasoning",
                "matched_criteria", "red_flags",
            ):
                setattr(model, attr, getattr(fresh, attr))
        await self._session.flush()
        await self._session.refresh(model)
        return analysis_to_entity(model)

    async def get_analysis(self, lead_id: UUID) -> LeadAnalysis | None:
        result = await self._session.execute(
            select(AnalysisModel).where(AnalysisModel.lead_id == lead_id)
        )
        model = result.scalar_one_or_none()
        return analysis_to_entity(model) if model else None
