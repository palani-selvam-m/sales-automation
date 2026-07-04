"""Export endpoints: trigger and download the qualified-lead Excel/CSV."""
from __future__ import annotations

from pathlib import Path
from uuid import UUID

from arq.connections import ArqRedis
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.core.config import settings
from app.domain.interfaces.repositories.campaign_repository import ICampaignRepository
from app.interface.dependencies import arq_pool, campaign_repository

router = APIRouter(prefix="/campaigns/{campaign_id}/export", tags=["exports"])


@router.post("", status_code=202)
async def trigger_export(
    campaign_id: UUID,
    repo: ICampaignRepository = Depends(campaign_repository),
    pool: ArqRedis = Depends(arq_pool),
) -> dict:
    campaign = await repo.get(campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    await pool.enqueue_job("export_to_excel", str(campaign_id))
    return {"status": "queued", "campaign_id": str(campaign_id)}


@router.get("/download")
async def download_export(
    campaign_id: UUID,
    repo: ICampaignRepository = Depends(campaign_repository),
) -> FileResponse:
    campaign = await repo.get(campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    path = Path(settings.export_dir) / f"campaign_{campaign_id}.xlsx"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Export not ready. Trigger it first.")
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=f"qualified_leads_{campaign_id}.xlsx",
    )
