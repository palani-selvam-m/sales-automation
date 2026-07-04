"""Rule-based pre-filter — Buckets A (firmographic) + E (disqualifiers).

Cheap, instant, no AI and no network. Runs before website analysis so we
never pay for AI on obviously-unfit leads. Also computes the firmographic (A)
and reachability (D) sub-scores used later by the scoring engine.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.domain.entities.lead import Lead
from app.domain.value_objects.criteria import FirmographicRules, ScoringWeights
from app.domain.value_objects.normalized_domain import domain_root, normalize_domain


@dataclass(slots=True)
class PrefilterOutcome:
    passed: bool
    reason: str | None            # populated when rejected
    firmographic_score: float     # Bucket A, 0..weights.firmographic
    reachability_score: float     # Bucket D, 0..weights.reachability


class PrefilterService:
    def __init__(self, rules: FirmographicRules, weights: ScoringWeights) -> None:
        self._rules = rules
        self._weights = weights

    # ---- Bucket E: hard disqualifiers ----
    def _disqualifier(self, lead: Lead) -> str | None:
        r = self._rules
        lead_root = domain_root(lead.normalized_domain)

        competitor_roots = {domain_root(d) for d in r.competitor_domains}
        if lead_root and lead_root in competitor_roots:
            return "Disqualified: competitor domain"

        customer_roots = {domain_root(d) for d in r.existing_customer_domains}
        if lead_root and lead_root in customer_roots:
            return "Disqualified: already an existing customer"

        if r.require_reachable_contact and not lead.reachable_contacts:
            return "Disqualified: no reachable decision-maker contact"

        if r.min_revenue is not None and lead.revenue is not None and lead.revenue < r.min_revenue:
            return f"Below revenue floor (${lead.revenue:,.0f} < ${r.min_revenue:,.0f})"
        if r.max_revenue is not None and lead.revenue is not None and lead.revenue > r.max_revenue:
            return f"Above revenue ceiling (${lead.revenue:,.0f} > ${r.max_revenue:,.0f})"

        if r.min_headcount is not None and lead.headcount is not None and lead.headcount < r.min_headcount:
            return f"Below headcount floor ({lead.headcount} < {r.min_headcount})"
        if r.max_headcount is not None and lead.headcount is not None and lead.headcount > r.max_headcount:
            return f"Above headcount ceiling ({lead.headcount} > {r.max_headcount})"

        if r.allowed_industries and lead.industry:
            if not any(ind.lower() in lead.industry.lower() for ind in r.allowed_industries):
                return f"Industry not in target list ({lead.industry})"

        if r.allowed_locations and lead.location:
            if not any(loc.lower() in lead.location.lower() for loc in r.allowed_locations):
                return f"Location not in target list ({lead.location})"

        return None

    # ---- Bucket A: firmographic quality score ----
    def _firmographic_score(self, lead: Lead) -> float:
        max_pts = self._weights.firmographic
        checks: list[bool] = []
        # Reward having and being within each configured band; unknown = neutral half-credit.
        r = self._rules
        if r.min_revenue is not None or r.max_revenue is not None:
            checks.append(lead.revenue is not None)
        if r.min_headcount is not None or r.max_headcount is not None:
            checks.append(lead.headcount is not None)
        if r.allowed_industries:
            checks.append(bool(lead.industry))
        if r.allowed_locations:
            checks.append(bool(lead.location))
        if not checks:
            return max_pts * 0.8  # no firmographic rules configured -> mostly credit
        ratio = sum(checks) / len(checks)
        return round(max_pts * ratio, 2)

    # ---- Bucket D: reachability score ----
    def _reachability_score(self, lead: Lead) -> float:
        max_pts = self._weights.reachability
        if lead.has_decision_maker:
            return float(max_pts)
        if lead.reachable_contacts:
            return round(max_pts * 0.6, 2)
        return 0.0

    def evaluate(self, lead: Lead) -> PrefilterOutcome:
        reason = self._disqualifier(lead)
        if reason is not None:
            return PrefilterOutcome(False, reason, 0.0, 0.0)
        return PrefilterOutcome(
            passed=True,
            reason=None,
            firmographic_score=self._firmographic_score(lead),
            reachability_score=self._reachability_score(lead),
        )
