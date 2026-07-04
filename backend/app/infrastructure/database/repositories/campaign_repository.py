"""SQLAlchemy implementation of ICampaignRepository."""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.domain.entities.campaign import Campaign
from app.domain.interfaces.repositories.campaign_repository import ICampaignRepository
from app.infrastructure.database.models.campaign_model import CampaignModel
from app.infrastructure.database.repositories.mappers import (
    apply_campaign_to_model,
    campaign_to_entity,
)


class SqlCampaignRepository(ICampaignRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, campaign: Campaign) -> Campaign:
        model = CampaignModel()
        apply_campaign_to_model(campaign, model)
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        # Commit now, not at request teardown: the caller enqueues an arq job
        # right after this returns, and the worker (a separate DB connection)
        # must see this row committed — otherwise it can race ahead of the
        # request's own transaction and find nothing ("Campaign ... vanished").
        await self._session.commit()
        return campaign_to_entity(model)

    async def get(self, campaign_id: UUID) -> Campaign | None:
        model = await self._session.get(CampaignModel, campaign_id)
        return campaign_to_entity(model) if model else None

    async def list(self, limit: int = 50, offset: int = 0) -> list[Campaign]:
        result = await self._session.execute(
            select(CampaignModel)
            .order_by(CampaignModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return [campaign_to_entity(m) for m in result.scalars().all()]

    async def update(self, campaign: Campaign) -> Campaign:
        if campaign.id is None:
            raise NotFoundError("Cannot update a campaign without an id")
        model = await self._session.get(CampaignModel, campaign.id)
        if model is None:
            raise NotFoundError(f"Campaign {campaign.id} not found")
        apply_campaign_to_model(campaign, model)
        await self._session.flush()
        await self._session.refresh(model)
        return campaign_to_entity(model)
