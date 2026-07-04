"""Translate between domain entities and SQLAlchemy models."""
from __future__ import annotations

from app.domain.entities.analysis import LeadAnalysis
from app.domain.entities.campaign import Campaign, CampaignStatus
from app.domain.entities.contact import Contact
from app.domain.entities.lead import Lead, LeadSource, LeadStage
from app.domain.value_objects.criteria import (
    FirmographicRules,
    QualificationCriteria,
    ScoringWeights,
)
from app.domain.value_objects.icp_filter import ICPFilter
from app.domain.value_objects.qualification_tier import QualificationTier
from app.infrastructure.database.models.analysis_model import AnalysisModel
from app.infrastructure.database.models.campaign_model import CampaignModel
from app.infrastructure.database.models.contact_model import ContactModel
from app.infrastructure.database.models.lead_model import LeadModel


# ---------- ICPFilter <-> dict ----------
def icp_to_dict(icp: ICPFilter) -> dict:
    return {
        "industries": icp.industries,
        "locations": icp.locations,
        "employee_ranges": icp.employee_ranges,
        "seniorities": icp.seniorities,
        "titles": icp.titles,
        "keywords": icp.keywords,
        "per_page": icp.per_page,
        "max_pages": icp.max_pages,
        "query_hint": icp.query_hint,
    }


def icp_from_dict(data: dict) -> ICPFilter:
    return ICPFilter(
        industries=data.get("industries", []),
        locations=data.get("locations", []),
        employee_ranges=data.get("employee_ranges", []),
        seniorities=data.get("seniorities", []),
        titles=data.get("titles", []),
        keywords=data.get("keywords", []),
        per_page=data.get("per_page", 25),
        max_pages=data.get("max_pages", 4),
        query_hint=data.get("query_hint", ""),
    )


# ---------- QualificationCriteria <-> dict ----------
def criteria_to_dict(c: QualificationCriteria) -> dict:
    r, w = c.rules, c.weights
    return {
        "rules": {
            "min_revenue": r.min_revenue,
            "max_revenue": r.max_revenue,
            "min_headcount": r.min_headcount,
            "max_headcount": r.max_headcount,
            "allowed_industries": r.allowed_industries,
            "allowed_locations": r.allowed_locations,
            "competitor_domains": r.competitor_domains,
            "existing_customer_domains": r.existing_customer_domains,
            "require_reachable_contact": r.require_reachable_contact,
        },
        "weights": {
            "firmographic": w.firmographic,
            "reachability": w.reachability,
            "business_fit": w.business_fit,
            "intent": w.intent,
        },
        "icp_description": c.icp_description,
        "reference_case_study": c.reference_case_study,
    }


def criteria_from_dict(data: dict) -> QualificationCriteria:
    rules_data = data.get("rules", {})
    weights_data = data.get("weights", {})
    return QualificationCriteria(
        rules=FirmographicRules(
            min_revenue=rules_data.get("min_revenue"),
            max_revenue=rules_data.get("max_revenue"),
            min_headcount=rules_data.get("min_headcount"),
            max_headcount=rules_data.get("max_headcount"),
            allowed_industries=rules_data.get("allowed_industries", []),
            allowed_locations=rules_data.get("allowed_locations", []),
            competitor_domains=rules_data.get("competitor_domains", []),
            existing_customer_domains=rules_data.get("existing_customer_domains", []),
            require_reachable_contact=rules_data.get("require_reachable_contact", False),
        ),
        weights=ScoringWeights(
            firmographic=weights_data.get("firmographic", 25),
            reachability=weights_data.get("reachability", 15),
            business_fit=weights_data.get("business_fit", 40),
            intent=weights_data.get("intent", 20),
        ),
        icp_description=data.get("icp_description", ""),
        reference_case_study=data.get("reference_case_study", ""),
    )


# ---------- Campaign ----------
def campaign_to_entity(m: CampaignModel) -> Campaign:
    return Campaign(
        id=m.id,
        name=m.name,
        icp_filter=icp_from_dict(m.icp_filter),
        criteria=criteria_from_dict(m.criteria),
        status=CampaignStatus(m.status),
        error=m.error,
        total_leads=m.total_leads,
        prefiltered_leads=m.prefiltered_leads,
        analyzed_leads=m.analyzed_leads,
        qualified_leads=m.qualified_leads,
        review_leads=m.review_leads,
        rejected_leads=m.rejected_leads,
        created_at=m.created_at,
        updated_at=m.updated_at,
    )


def apply_campaign_to_model(entity: Campaign, m: CampaignModel) -> None:
    m.name = entity.name
    m.status = entity.status.value
    m.error = entity.error
    m.icp_filter = icp_to_dict(entity.icp_filter)
    m.criteria = criteria_to_dict(entity.criteria)
    m.total_leads = entity.total_leads
    m.prefiltered_leads = entity.prefiltered_leads
    m.analyzed_leads = entity.analyzed_leads
    m.qualified_leads = entity.qualified_leads
    m.review_leads = entity.review_leads
    m.rejected_leads = entity.rejected_leads


# ---------- Contact ----------
def contact_to_entity(m: ContactModel) -> Contact:
    return Contact(
        id=m.id,
        lead_id=m.lead_id,
        name=m.name,
        title=m.title,
        email=m.email,
        phone=m.phone,
        linkedin_url=m.linkedin_url,
        seniority=m.seniority,
        email_verified=m.email_verified,
    )


def contact_to_model(entity: Contact) -> ContactModel:
    return ContactModel(
        name=entity.name,
        title=entity.title,
        email=entity.email,
        phone=entity.phone,
        linkedin_url=entity.linkedin_url,
        seniority=entity.seniority,
        email_verified=entity.email_verified,
    )


# ---------- Lead ----------
def lead_to_entity(m: LeadModel) -> Lead:
    return Lead(
        id=m.id,
        campaign_id=m.campaign_id,
        company_name=m.company_name,
        domain=m.domain,
        website_url=m.website_url,
        revenue=m.revenue,
        headcount=m.headcount,
        industry=m.industry,
        location=m.location,
        founded_year=m.founded_year,
        apollo_organization_id=m.apollo_organization_id,
        source=LeadSource(m.source),
        stage=LeadStage(m.stage),
        prefilter_reason=m.prefilter_reason,
        raw_context=m.raw_context or {},
        contacts=[contact_to_entity(c) for c in m.contacts],
    )


def lead_to_model(entity: Lead) -> LeadModel:
    m = LeadModel(
        campaign_id=entity.campaign_id,
        company_name=entity.company_name,
        domain=entity.domain,
        website_url=entity.website_url,
        revenue=entity.revenue,
        headcount=entity.headcount,
        industry=entity.industry,
        location=entity.location,
        founded_year=entity.founded_year,
        apollo_organization_id=entity.apollo_organization_id,
        source=entity.source.value,
        stage=entity.stage.value,
        prefilter_reason=entity.prefilter_reason,
        raw_context=entity.raw_context,
    )
    m.contacts = [contact_to_model(c) for c in entity.contacts]
    return m


# ---------- Analysis ----------
def analysis_to_entity(m: AnalysisModel) -> LeadAnalysis:
    return LeadAnalysis(
        id=m.id,
        lead_id=m.lead_id,
        fit_score=m.fit_score,
        intent_score=m.intent_score,
        firmographic_score=m.firmographic_score,
        reachability_score=m.reachability_score,
        final_score=m.final_score,
        tier=QualificationTier(m.tier),
        business_model=m.business_model,
        revenue_signal=m.revenue_signal,
        reasoning=m.reasoning,
        matched_criteria=m.matched_criteria or [],
        red_flags=m.red_flags or [],
    )


def analysis_to_model(entity: LeadAnalysis) -> AnalysisModel:
    return AnalysisModel(
        lead_id=entity.lead_id,
        fit_score=entity.fit_score,
        intent_score=entity.intent_score,
        firmographic_score=entity.firmographic_score,
        reachability_score=entity.reachability_score,
        final_score=entity.final_score,
        tier=entity.tier.value,
        business_model=entity.business_model,
        revenue_signal=entity.revenue_signal,
        reasoning=entity.reasoning,
        matched_criteria=entity.matched_criteria,
        red_flags=entity.red_flags,
    )
