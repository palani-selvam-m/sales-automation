"""arq job functions — the lead-gen pipeline stages.

Chain: fetch_apollo_leads -> rule_prefilter -> analyze_campaign
       -> export_to_excel. Each stage updates the campaign's status/counters
so the UI can poll progress.
"""
from __future__ import annotations

import asyncio
from uuid import UUID

from app.application.services.prefilter_service import PrefilterService
from app.application.services.qualification_service import QualificationService
from app.application.use_cases.export_to_excel import ExportToExcelUseCase
from app.core.config import settings
from app.core.logging import get_logger
from app.domain.entities.campaign import CampaignStatus
from app.domain.entities.lead import Lead, LeadStage
from app.domain.interfaces.services.website_fetch_port import WebsiteContent
from app.domain.value_objects.qualification_tier import QualificationTier
from app.infrastructure.integrations.apollo.apollo_filter_service import ApolloFilterService
from app.infrastructure.integrations.openai.openai_analyst_service import OpenAIAnalystService
from app.infrastructure.integrations.websearch.websearch_lead_source_service import (
    WebSearchLeadSourceService,
)
from app.infrastructure.integrations.website.website_fetch_service import WebsiteFetchService
from app.infrastructure.workers.uow import unit_of_work

logger = get_logger(__name__)


async def _set_status(campaign_id: UUID, status: CampaignStatus, **counters) -> None:
    async with unit_of_work() as (campaigns, _leads):
        campaign = await campaigns.get(campaign_id)
        if campaign is None:
            return
        campaign.status = status
        for key, value in counters.items():
            setattr(campaign, key, value)
        await campaigns.update(campaign)


# ---------- Stage 1: fetch ----------
async def fetch_apollo_leads(ctx: dict, campaign_id_str: str) -> None:
    campaign_id = UUID(campaign_id_str)
    logger.info("[%s] fetch_apollo_leads", campaign_id)
    await _set_status(campaign_id, CampaignStatus.FETCHING)

    async with unit_of_work() as (campaigns, leads_repo):
        campaign = await campaigns.get(campaign_id)
        if campaign is None:
            logger.error("Campaign %s vanished", campaign_id)
            return
        apollo = ApolloFilterService()
        try:
            found = await apollo.search(campaign.icp_filter)
        except Exception as exc:  # noqa: BLE001
            # Committed in its own transaction: the one we're in is about to be
            # rolled back by unit_of_work's except-clause because we re-raise.
            await _set_status(campaign_id, CampaignStatus.FAILED, error=f"Apollo fetch failed: {exc}")
            raise
        for lead in found:
            lead.campaign_id = campaign_id
        await leads_repo.bulk_create(found)
        campaign.total_leads = len(found)
        campaign.status = CampaignStatus.PREFILTERING
        await campaigns.update(campaign)

    await ctx["redis"].enqueue_job("rule_prefilter", campaign_id_str)


# ---------- Stage 1 (fallback): fetch via Exa/Tavily web search ----------
async def fetch_websearch_leads(ctx: dict, campaign_id_str: str) -> None:
    """Used instead of fetch_apollo_leads when APOLLO_API_KEY is unset.

    See app.application.services.lead_source_selector for how the two jobs
    are chosen between at campaign-creation time.
    """
    campaign_id = UUID(campaign_id_str)
    logger.info("[%s] fetch_websearch_leads", campaign_id)
    await _set_status(campaign_id, CampaignStatus.FETCHING)

    async with unit_of_work() as (campaigns, leads_repo):
        campaign = await campaigns.get(campaign_id)
        if campaign is None:
            logger.error("Campaign %s vanished", campaign_id)
            return
        source = WebSearchLeadSourceService()
        try:
            found = await source.search(campaign.icp_filter)

            semaphore = asyncio.Semaphore(settings.fetch_concurrency)

            async def bounded_enrich(lead: Lead) -> Lead:
                async with semaphore:
                    try:
                        return await source.enrich(lead)
                    except Exception as exc:  # noqa: BLE001 — one bad site shouldn't kill the run
                        logger.warning("Enrich failed for %s: %s", lead.company_name, exc)
                        return lead

            found = await asyncio.gather(*(bounded_enrich(lead) for lead in found))
        except Exception as exc:  # noqa: BLE001
            # Committed in its own transaction: the one we're in is about to be
            # rolled back by unit_of_work's except-clause because we re-raise.
            await _set_status(
                campaign_id, CampaignStatus.FAILED, error=f"Web search fetch failed: {exc}"
            )
            raise
        for lead in found:
            lead.campaign_id = campaign_id
        await leads_repo.bulk_create(found)
        campaign.total_leads = len(found)
        campaign.status = CampaignStatus.PREFILTERING
        await campaigns.update(campaign)

    await ctx["redis"].enqueue_job("rule_prefilter", campaign_id_str)


# ---------- Stage 2: rule prefilter ----------
async def rule_prefilter(ctx: dict, campaign_id_str: str) -> None:
    campaign_id = UUID(campaign_id_str)
    logger.info("[%s] rule_prefilter", campaign_id)

    async with unit_of_work() as (campaigns, leads_repo):
        campaign = await campaigns.get(campaign_id)
        if campaign is None:
            return
        prefilter = PrefilterService(campaign.criteria.rules, campaign.criteria.weights)
        raw_leads = await leads_repo.list_by_campaign(
            campaign_id, stage=LeadStage.RAW, limit=10_000
        )
        passed = 0
        for lead in raw_leads:
            outcome = prefilter.evaluate(lead)
            if outcome.passed:
                lead.stage = LeadStage.PREFILTERED
                passed += 1
            else:
                lead.stage = LeadStage.REJECTED_RULE
                lead.prefilter_reason = outcome.reason
            await leads_repo.update(lead)
        campaign.prefiltered_leads = passed
        campaign.status = CampaignStatus.ANALYZING
        await campaigns.update(campaign)

    await ctx["redis"].enqueue_job("analyze_campaign", campaign_id_str)


# ---------- Stage 3: AI analysis (bounded-concurrency fan-out) ----------
async def _analyze_one(
    lead: Lead,
    criteria,
    website_service: WebsiteFetchService,
    analyst: OpenAIAnalystService,
    scorer: QualificationService,
    prefilter: PrefilterService,
):
    prefetched = lead.raw_context.get("prefetched_website")
    website = (
        WebsiteContent(**prefetched)
        if prefetched
        else await website_service.fetch(lead.website_url or lead.domain or "")
    )
    analysis = await analyst.analyze(lead, website, criteria)
    ad = prefilter.evaluate(lead)  # recompute Bucket A + D (cheap, pure)
    scorer.finalize(analysis, ad.firmographic_score, ad.reachability_score)
    return lead, analysis


async def analyze_campaign(ctx: dict, campaign_id_str: str) -> None:
    campaign_id = UUID(campaign_id_str)
    logger.info("[%s] analyze_campaign", campaign_id)

    async with unit_of_work() as (campaigns, leads_repo):
        campaign = await campaigns.get(campaign_id)
        if campaign is None:
            return
        criteria = campaign.criteria
        leads = await leads_repo.list_by_campaign(
            campaign_id, stage=LeadStage.PREFILTERED, limit=10_000
        )

        website_service = WebsiteFetchService()
        analyst = OpenAIAnalystService()
        scorer = QualificationService(criteria.weights)
        prefilter = PrefilterService(criteria.rules, criteria.weights)

        semaphore = asyncio.Semaphore(settings.fetch_concurrency)

        async def bounded(lead: Lead):
            async with semaphore:
                try:
                    return await _analyze_one(
                        lead, criteria, website_service, analyst, scorer, prefilter
                    )
                except Exception as exc:  # noqa: BLE001 — one bad lead shouldn't kill the run
                    logger.warning("Analysis failed for %s: %s", lead.company_name, exc)
                    return None

        results = await asyncio.gather(*(bounded(lead) for lead in leads))

        qualified = review = rejected = 0
        for result in results:
            if result is None:
                continue
            lead, analysis = result
            await leads_repo.save_analysis(analysis)
            lead.stage = LeadStage.ANALYZED
            await leads_repo.update(lead)
            if analysis.tier == QualificationTier.QUALIFIED:
                qualified += 1
            elif analysis.tier == QualificationTier.REVIEW:
                review += 1
            else:
                rejected += 1

        campaign.analyzed_leads = qualified + review + rejected
        campaign.qualified_leads = qualified
        campaign.review_leads = review
        campaign.rejected_leads = rejected
        campaign.status = CampaignStatus.EXPORTING
        await campaigns.update(campaign)

    await ctx["redis"].enqueue_job("export_to_excel", campaign_id_str)


# ---------- Stage 4: export ----------
async def export_to_excel(ctx: dict, campaign_id_str: str) -> None:
    campaign_id = UUID(campaign_id_str)
    logger.info("[%s] export_to_excel", campaign_id)
    async with unit_of_work() as (campaigns, leads_repo):
        export = ExportToExcelUseCase(leads_repo)
        await export.execute(campaign_id)
        campaign = await campaigns.get(campaign_id)
        if campaign is not None:
            campaign.status = CampaignStatus.COMPLETE
            await campaigns.update(campaign)
