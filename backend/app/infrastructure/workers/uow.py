"""Unit-of-work helper for worker jobs: a session + repositories, committed together."""
from __future__ import annotations

from contextlib import asynccontextmanager

from app.infrastructure.database.database import async_session_factory
from app.infrastructure.database.repositories.campaign_repository import (
    SqlCampaignRepository,
)
from app.infrastructure.database.repositories.lead_repository import SqlLeadRepository


@asynccontextmanager
async def unit_of_work():
    """Yields (campaign_repo, lead_repo) bound to one transaction."""
    async with async_session_factory() as session:
        try:
            yield SqlCampaignRepository(session), SqlLeadRepository(session)
            await session.commit()
        except Exception:
            await session.rollback()
            raise
