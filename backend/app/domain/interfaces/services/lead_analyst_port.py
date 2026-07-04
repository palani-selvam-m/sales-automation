"""Port: the AI analyst that reads a website and scores fit (Claude)."""
from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities.analysis import LeadAnalysis
from app.domain.entities.lead import Lead
from app.domain.interfaces.services.website_fetch_port import WebsiteContent
from app.domain.value_objects.criteria import QualificationCriteria


class ILeadAnalystService(ABC):
    @abstractmethod
    async def analyze(
        self,
        lead: Lead,
        website: WebsiteContent,
        criteria: QualificationCriteria,
    ) -> LeadAnalysis:
        """Read the website against the criteria and return a scored analysis.

        Returns the AI-derived fit/intent scores, matched criteria, red flags,
        and reasoning. Firmographic/reachability scores and the final tier are
        computed later by the qualification service.
        """
