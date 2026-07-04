"""Use case: create a campaign and kick off the lead-gen pipeline."""
from __future__ import annotations

from app.application.services.lead_source_selector import resolve_source_job
from app.core.logging import get_logger
from app.domain.entities.campaign import Campaign, CampaignStatus
from app.domain.interfaces.repositories.campaign_repository import ICampaignRepository
from app.domain.value_objects.criteria import (
    FirmographicRules,
    QualificationCriteria,
    ScoringWeights,
)
from app.domain.value_objects.icp_filter import ICPFilter
from app.interface.schemas.campaign_schema import CampaignCreate

logger = get_logger(__name__)


def _to_domain(payload: CampaignCreate) -> Campaign:
    c = payload.criteria
    icp = ICPFilter(**payload.icp_filter.model_dump(), query_hint=c.icp_description)
    criteria = QualificationCriteria(
        rules=FirmographicRules(**c.rules.model_dump()),
        weights=ScoringWeights(**c.weights.model_dump()),
        icp_description=c.icp_description,
        reference_case_study=c.reference_case_study,
    )
    return Campaign(name=payload.name, icp_filter=icp, criteria=criteria)


class CreateCampaignUseCase:
    """Persists a campaign and enqueues the first pipeline job."""

    def __init__(
        self,
        campaign_repo: ICampaignRepository,
        enqueue,  # Callable[[str, ...], Awaitable] — arq enqueue_job
    ) -> None:
        self._campaigns = campaign_repo
        self._enqueue = enqueue

    async def execute(self, payload: CampaignCreate) -> Campaign:
        job_name = resolve_source_job()  # raises ValidationError if no source key is configured
        campaign = _to_domain(payload)
        campaign.status = CampaignStatus.PENDING
        saved = await self._campaigns.create(campaign)
        assert saved.id is not None
        await self._enqueue(job_name, str(saved.id))
        logger.info("Campaign %s created and queued for %s", saved.id, job_name)
        return saved
