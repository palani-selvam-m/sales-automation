"""Port: persistence for campaigns."""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.campaign import Campaign


class ICampaignRepository(ABC):
    @abstractmethod
    async def create(self, campaign: Campaign) -> Campaign: ...

    @abstractmethod
    async def get(self, campaign_id: UUID) -> Campaign | None: ...

    @abstractmethod
    async def list(self, limit: int = 50, offset: int = 0) -> list[Campaign]: ...

    @abstractmethod
    async def update(self, campaign: Campaign) -> Campaign: ...
