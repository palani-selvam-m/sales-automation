"""Campaign endpoints: create, list, get status."""
from __future__ import annotations

from uuid import UUID

from arq.connections import ArqRedis
from fastapi import APIRouter, Depends, HTTPException, status

from app.application.use_cases.create_campaign import CreateCampaignUseCase
from app.core.exceptions import ValidationError
from app.domain.interfaces.repositories.campaign_repository import ICampaignRepository
from app.interface.dependencies import arq_pool, campaign_repository
from app.interface.schemas.campaign_schema import CampaignCreate, CampaignOut

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


def _to_out(c) -> CampaignOut:
    return CampaignOut(
        id=c.id,
        name=c.name,
        status=c.status.value,
        error=c.error,
        total_leads=c.total_leads,
        prefiltered_leads=c.prefiltered_leads,
        analyzed_leads=c.analyzed_leads,
        qualified_leads=c.qualified_leads,
        review_leads=c.review_leads,
        rejected_leads=c.rejected_leads,
        created_at=c.created_at,
        updated_at=c.updated_at,
    )


@router.post("", response_model=CampaignOut, status_code=status.HTTP_201_CREATED)
async def create_campaign(
    payload: CampaignCreate,
    repo: ICampaignRepository = Depends(campaign_repository),
    pool: ArqRedis = Depends(arq_pool),
) -> CampaignOut:
    use_case = CreateCampaignUseCase(repo, pool.enqueue_job)
    try:
        campaign = await use_case.execute(payload)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return _to_out(campaign)


@router.get("", response_model=list[CampaignOut])
async def list_campaigns(
    limit: int = 50,
    offset: int = 0,
    repo: ICampaignRepository = Depends(campaign_repository),
) -> list[CampaignOut]:
    campaigns = await repo.list(limit=limit, offset=offset)
    return [_to_out(c) for c in campaigns]


@router.get("/{campaign_id}", response_model=CampaignOut)
async def get_campaign(
    campaign_id: UUID,
    repo: ICampaignRepository = Depends(campaign_repository),
) -> CampaignOut:
    campaign = await repo.get(campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return _to_out(campaign)
