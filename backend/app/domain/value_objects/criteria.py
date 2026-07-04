"""Qualification criteria and the scoring model (Buckets A–E).

This is the explicit, auditable form of the analyst's mental checklist.
Pure logic: given Apollo firmographics + the AI analyst's website read,
produce a 0–100 score and a tier. No I/O here.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class FirmographicRules:
    """Bucket A + E — cheap rule-based gate evaluated from Apollo data alone."""

    min_revenue: float | None = None            # USD; None = no floor
    max_revenue: float | None = None
    min_headcount: int | None = None
    max_headcount: int | None = None
    allowed_industries: list[str] = field(default_factory=list)   # empty = any
    allowed_locations: list[str] = field(default_factory=list)    # empty = any
    # Bucket E disqualifiers
    competitor_domains: list[str] = field(default_factory=list)
    existing_customer_domains: list[str] = field(default_factory=list)
    # Must have a verified email or phone. Defaults off: web-search-sourced
    # leads only get contacts on a best-effort basis (no Apollo-grade
    # verified-contact database), so requiring one would reject most of them.
    require_reachable_contact: bool = False


@dataclass(frozen=True, slots=True)
class ScoringWeights:
    """How much each bucket contributes to the final 0–100 score.

    Buckets A + D come from Apollo (rule-based). Buckets B + C come from the
    AI analyst's 0–100 fit read, split by how much weight fit vs. intent carry.
    Weights should sum to 100.
    """

    firmographic: int = 25   # Bucket A — passes the rule gate cleanly
    reachability: int = 15   # Bucket D — decision-maker + verified contact
    business_fit: int = 40   # Bucket B — AI: does their business match our ICP
    intent: int = 20         # Bucket C — AI: hiring/funding/tech/pain signals

    def total(self) -> int:
        return self.firmographic + self.reachability + self.business_fit + self.intent


@dataclass(frozen=True, slots=True)
class QualificationCriteria:
    """Full criteria for a campaign: the rule gate + scoring weights + AI guidance."""

    rules: FirmographicRules = field(default_factory=FirmographicRules)
    weights: ScoringWeights = field(default_factory=ScoringWeights)
    # Free-text guidance handed to the AI analyst describing the ideal customer.
    icp_description: str = ""
    # A reference case study / success story used to anchor the fit judgment.
    reference_case_study: str = ""
