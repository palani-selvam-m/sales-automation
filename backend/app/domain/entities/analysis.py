"""LeadAnalysis entity — the AI analyst's structured verdict on a lead."""
from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID

from app.domain.value_objects.qualification_tier import QualificationTier


@dataclass(slots=True)
class LeadAnalysis:
    """Output of the AI analyst plus the final combined score/tier.

    `fit_score` / `intent_score` are the analyst's 0–100 reads of Buckets B and C.
    `final_score` is the weighted combination with the rule-based buckets,
    computed by the qualification service (not the analyst).
    """

    lead_id: UUID
    fit_score: float                    # Bucket B — business fit (AI, 0–100)
    intent_score: float                 # Bucket C — intent signals (AI, 0–100)
    business_model: str | None = None   # "B2B" | "B2C" | "B2B2C" | ...
    matched_criteria: list[str] = field(default_factory=list)
    red_flags: list[str] = field(default_factory=list)
    revenue_signal: str | None = None
    reasoning: str = ""                 # human-readable justification

    # Filled in by the scoring engine, not the analyst:
    firmographic_score: float = 0.0     # Bucket A
    reachability_score: float = 0.0     # Bucket D
    final_score: float = 0.0
    tier: QualificationTier = QualificationTier.REJECTED

    id: UUID | None = None
