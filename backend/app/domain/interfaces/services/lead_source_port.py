"""Port: a source of raw leads (implemented by Apollo in infrastructure)."""
from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.lead import Lead
from app.domain.value_objects.icp_filter import ICPFilter


class ILeadSourceService(ABC):
    @abstractmethod
    async def search(self, icp: ICPFilter) -> list[Lead]:
        """Return raw leads matching the ICP filter."""

    @abstractmethod
    async def enrich(self, lead: Lead) -> Lead:
        """Fill in missing contact/firmographic data for a single lead."""
