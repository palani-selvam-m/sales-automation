import pytest

from app.application.services.lead_source_selector import (
    APOLLO_JOB,
    WEBSEARCH_JOB,
    resolve_source_job,
)
from app.core.config import settings
from app.core.exceptions import ValidationError


@pytest.fixture(autouse=True)
def _clear_keys(monkeypatch):
    monkeypatch.setattr(settings, "apollo_api_key", "")
    monkeypatch.setattr(settings, "exa_api_key", "")
    monkeypatch.setattr(settings, "tavily_api_key", "")


def test_prefers_apollo_when_configured(monkeypatch):
    monkeypatch.setattr(settings, "apollo_api_key", "apollo-key")
    monkeypatch.setattr(settings, "exa_api_key", "exa-key")
    assert resolve_source_job() == APOLLO_JOB


def test_falls_back_to_websearch_with_exa_only(monkeypatch):
    monkeypatch.setattr(settings, "exa_api_key", "exa-key")
    assert resolve_source_job() == WEBSEARCH_JOB


def test_falls_back_to_websearch_with_tavily_only(monkeypatch):
    monkeypatch.setattr(settings, "tavily_api_key", "tavily-key")
    assert resolve_source_job() == WEBSEARCH_JOB


def test_raises_when_no_source_configured():
    with pytest.raises(ValidationError):
        resolve_source_job()
