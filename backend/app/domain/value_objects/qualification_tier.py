"""Qualification tier — the outcome of scoring a lead."""
from __future__ import annotations

from enum import Enum


class QualificationTier(str, Enum):
    QUALIFIED = "qualified"   # auto-accept, export
    REVIEW = "review"         # borderline, human confirms
    REJECTED = "rejected"     # logged, not exported

    @classmethod
    def from_score(
        cls,
        score: float,
        qualified_threshold: int = 75,
        review_threshold: int = 50,
    ) -> "QualificationTier":
        if score >= qualified_threshold:
            return cls.QUALIFIED
        if score >= review_threshold:
            return cls.REVIEW
        return cls.REJECTED
