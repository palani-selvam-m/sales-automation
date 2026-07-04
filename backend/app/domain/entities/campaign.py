"""Campaign entity — one lead-generation + qualification run."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from uuid import UUID

from app.domain.value_objects.criteria import QualificationCriteria
from app.domain.value_objects.icp_filter import ICPFilter


class CampaignStatus(str, Enum):
    PENDING = "pending"
    FETCHING = "fetching"          # pulling from Apollo
    PREFILTERING = "prefiltering"  # rule gate
    ANALYZING = "analyzing"        # AI analyst fan-out
    SCORING = "scoring"
    EXPORTING = "exporting"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass(slots=True)
class Campaign:
    name: str
    icp_filter: ICPFilter
    criteria: QualificationCriteria
    status: CampaignStatus = CampaignStatus.PENDING
    error: str | None = None
    # Progress counters surfaced to the UI.
    total_leads: int = 0
    prefiltered_leads: int = 0
    analyzed_leads: int = 0
    qualified_leads: int = 0
    review_leads: int = 0
    rejected_leads: int = 0
    id: UUID | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
