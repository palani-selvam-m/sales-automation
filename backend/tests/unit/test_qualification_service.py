from app.application.services.qualification_service import QualificationService
from app.domain.entities.analysis import LeadAnalysis
from app.domain.value_objects.criteria import ScoringWeights
from app.domain.value_objects.qualification_tier import QualificationTier
from uuid import uuid4


WEIGHTS = ScoringWeights(firmographic=25, reachability=15, business_fit=40, intent=20)


def _analysis(fit, intent):
    return LeadAnalysis(lead_id=uuid4(), fit_score=fit, intent_score=intent)


def test_perfect_lead_is_qualified():
    svc = QualificationService(WEIGHTS, qualified_threshold=75, review_threshold=50)
    a = svc.finalize(_analysis(100, 100), firmographic_score=25, reachability_score=15)
    assert a.final_score == 100
    assert a.tier == QualificationTier.QUALIFIED


def test_midrange_lead_is_review():
    svc = QualificationService(WEIGHTS, qualified_threshold=75, review_threshold=50)
    # A+D full (40), B/C moderate: fit 50 -> 20, intent 50 -> 10 => 70 total
    a = svc.finalize(_analysis(50, 50), firmographic_score=25, reachability_score=15)
    assert a.final_score == 70
    assert a.tier == QualificationTier.REVIEW


def test_poor_fit_is_rejected():
    svc = QualificationService(WEIGHTS, qualified_threshold=75, review_threshold=50)
    a = svc.finalize(_analysis(10, 0), firmographic_score=5, reachability_score=0)
    assert a.tier == QualificationTier.REJECTED


def test_tier_from_score_boundaries():
    assert QualificationTier.from_score(75) == QualificationTier.QUALIFIED
    assert QualificationTier.from_score(50) == QualificationTier.REVIEW
    assert QualificationTier.from_score(49.9) == QualificationTier.REJECTED
