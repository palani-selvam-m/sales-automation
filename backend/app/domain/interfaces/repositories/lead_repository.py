"""Port: persistence for leads and their analyses."""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.analysis import LeadAnalysis
from app.domain.entities.lead import Lead, LeadStage
from app.domain.value_objects.qualification_tier import QualificationTier


class ILeadRepository(ABC):
    @abstractmethod
    async def bulk_create(self, leads: list[Lead]) -> list[Lead]: ...

    @abstractmethod
    async def get(self, lead_id: UUID) -> Lead | None: ...

    @abstractmethod
    async def list_by_campaign(
        self,
        campaign_id: UUID,
        stage: LeadStage | None = None,
        tier: QualificationTier | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Lead]: ...

    @abstractmethod
    async def update(self, lead: Lead) -> Lead: ...

    @abstractmethod
    async def save_analysis(self, analysis: LeadAnalysis) -> LeadAnalysis: ...

    @abstractmethod
    async def get_analysis(self, lead_id: UUID) -> LeadAnalysis | None: ...
