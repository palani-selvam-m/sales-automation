from app.application.services.prefilter_service import PrefilterService
from app.domain.entities.contact import Contact
from app.domain.entities.lead import Lead
from app.domain.value_objects.criteria import FirmographicRules, ScoringWeights


def _lead(**kw) -> Lead:
    defaults = dict(
        company_name="Acme",
        domain="acme.com",
        revenue=10_000_000,
        headcount=200,
        industry="Logistics",
        location="Mumbai, India",
        contacts=[Contact(name="Jane VP", seniority="vp", email="jane@acme.com", email_verified=True)],
    )
    defaults.update(kw)
    return Lead(**defaults)


WEIGHTS = ScoringWeights()


def test_passes_when_within_all_bands():
    rules = FirmographicRules(
        min_revenue=5_000_000, max_revenue=500_000_000,
        min_headcount=50, max_headcount=1000,
        allowed_industries=["Logistics"], allowed_locations=["India"],
    )
    outcome = PrefilterService(rules, WEIGHTS).evaluate(_lead())
    assert outcome.passed
    assert outcome.firmographic_score > 0
    assert outcome.reachability_score == WEIGHTS.reachability  # decision-maker present


def test_rejects_below_revenue_floor():
    rules = FirmographicRules(min_revenue=5_000_000)
    outcome = PrefilterService(rules, WEIGHTS).evaluate(_lead(revenue=1_000_000))
    assert not outcome.passed
    assert "revenue floor" in outcome.reason


def test_rejects_competitor():
    rules = FirmographicRules(competitor_domains=["www.acme.com"])
    outcome = PrefilterService(rules, WEIGHTS).evaluate(_lead())
    assert not outcome.passed
    assert "competitor" in outcome.reason


def test_rejects_when_no_reachable_contact():
    rules = FirmographicRules(require_reachable_contact=True)
    outcome = PrefilterService(rules, WEIGHTS).evaluate(_lead(contacts=[]))
    assert not outcome.passed
    assert "reachable" in outcome.reason


def test_rejects_wrong_industry():
    rules = FirmographicRules(allowed_industries=["Fintech"])
    outcome = PrefilterService(rules, WEIGHTS).evaluate(_lead(industry="Logistics"))
    assert not outcome.passed
