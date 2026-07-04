"""Scoring engine — combines Buckets A–D into a final 0–100 score and tier.

Bucket A (firmographic) + D (reachability) come from the prefilter.
Bucket B (business fit) + C (intent) come from the AI analyst as 0–100 reads,
scaled by their configured weights. Pure logic, fully unit-testable.
"""
from __future__ import annotations

from app.core.config import settings
from app.domain.entities.analysis import LeadAnalysis
from app.domain.value_objects.criteria import ScoringWeights
from app.domain.value_objects.qualification_tier import QualificationTier


class QualificationService:
    def __init__(
        self,
        weights: ScoringWeights,
        qualified_threshold: int | None = None,
        review_threshold: int | None = None,
    ) -> None:
        self._weights = weights
        self._qualified = qualified_threshold or settings.qualified_threshold
        self._review = review_threshold or settings.review_threshold

    def finalize(
        self,
        analysis: LeadAnalysis,
        firmographic_score: float,
        reachability_score: float,
    ) -> LeadAnalysis:
        w = self._weights
        # AI reads are 0-100; scale into their weighted share of the total.
        business_pts = (analysis.fit_score / 100.0) * w.business_fit
        intent_pts = (analysis.intent_score / 100.0) * w.intent

        final = firmographic_score + reachability_score + business_pts + intent_pts
        # Normalize to 0-100 in case weights don't sum to exactly 100.
        total_weight = w.total() or 100
        final_normalized = round(final / total_weight * 100, 2)

        analysis.firmographic_score = round(firmographic_score, 2)
        analysis.reachability_score = round(reachability_score, 2)
        analysis.final_score = final_normalized
        analysis.tier = QualificationTier.from_score(
            final_normalized, self._qualified, self._review
        )
        return analysis
