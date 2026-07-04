"""FastAPI dependency-injection wiring."""
from __future__ import annotations

from collections.abc import AsyncIterator

from arq.connections import ArqRedis
from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.interfaces.repositories.campaign_repository import ICampaignRepository
from app.domain.interfaces.repositories.lead_repository import ILeadRepository
from app.infrastructure.database.database import get_session
from app.infrastructure.database.repositories.campaign_repository import (
    SqlCampaignRepository,
)
from app.infrastructure.database.repositories.lead_repository import SqlLeadRepository


async def db_session() -> AsyncIterator[AsyncSession]:
    async for session in get_session():
        yield session


def campaign_repository(
    session: AsyncSession = Depends(db_session),
) -> ICampaignRepository:
    return SqlCampaignRepository(session)


def lead_repository(
    session: AsyncSession = Depends(db_session),
) -> ILeadRepository:
    return SqlLeadRepository(session)


def arq_pool(request: Request) -> ArqRedis:
    """The arq pool created once in the app lifespan."""
    return request.app.state.arq_pool
