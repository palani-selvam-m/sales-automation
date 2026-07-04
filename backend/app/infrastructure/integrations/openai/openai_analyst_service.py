"""OpenAI-backed AI analyst — implements ILeadAnalystService.

Reads the fetched website text against the campaign's ICP + criteria and
returns a structured fit/intent assessment. We force a single function call so
GPT must return well-formed JSON matching our schema (no free-text parsing).

This is the OpenAI (GPT-4o) counterpart of ClaudeAnalystService. The schema,
prompt, and returned LeadAnalysis are identical — only the SDK call shape and
tool-result extraction differ (Anthropic tool-use vs OpenAI function calling).
"""
from __future__ import annotations

import json

from openai import AsyncOpenAI

from app.core.config import settings
from app.core.exceptions import AnalystError
from app.core.logging import get_logger
from app.domain.entities.analysis import LeadAnalysis
from app.domain.entities.lead import Lead
from app.domain.interfaces.services.lead_analyst_port import ILeadAnalystService
from app.domain.interfaces.services.website_fetch_port import WebsiteContent
from app.domain.value_objects.criteria import QualificationCriteria

logger = get_logger(__name__)

# OpenAI function-calling schema. The `parameters` block is the same JSON Schema
# Anthropic uses under `input_schema`.
_ANALYSIS_TOOL = {
    "type": "function",
    "function": {
        "name": "submit_lead_analysis",
        "description": "Submit the structured qualification analysis for this company.",
        "parameters": {
            "type": "object",
            "properties": {
                "business_model": {
                    "type": "string",
                    "description": "Primary model, e.g. B2B, B2C, B2B2C, marketplace.",
                },
                "fit_score": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100,
                    "description": "How well the company's business matches our ICP (Bucket B).",
                },
                "intent_score": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100,
                    "description": "Strength of timing/intent signals: hiring, funding, expansion, tech adoption, pain-point mentions (Bucket C).",
                },
                "revenue_signal": {
                    "type": "string",
                    "description": "Any revenue/size signal inferred from the site, or 'unknown'.",
                },
                "matched_criteria": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Concrete ICP criteria this company satisfies.",
                },
                "red_flags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Reasons this may NOT be a good fit.",
                },
                "reasoning": {
                    "type": "string",
                    "description": "2-4 sentence justification a salesperson can read and trust.",
                },
            },
            "required": [
                "business_model", "fit_score", "intent_score",
                "matched_criteria", "red_flags", "reasoning",
            ],
        },
    },
}


def _build_prompt(lead: Lead, website: WebsiteContent, criteria: QualificationCriteria) -> str:
    firmo = (
        f"Company: {lead.company_name}\n"
        f"Domain: {lead.domain or 'unknown'}\n"
        f"Industry (Apollo): {lead.industry or 'unknown'}\n"
        f"Revenue (Apollo): {lead.revenue or 'unknown'}\n"
        f"Headcount (Apollo): {lead.headcount or 'unknown'}\n"
        f"Location (Apollo): {lead.location or 'unknown'}\n"
    )
    case_study = (
        f"\nReference success story (anchor your judgment to this ideal):\n{criteria.reference_case_study}\n"
        if criteria.reference_case_study
        else ""
    )
    return (
        "You are a B2B sales lead-qualification analyst. Decide how well this "
        "company fits our Ideal Customer Profile, exactly as a human analyst would "
        "after visiting the company's website.\n\n"
        f"## Our Ideal Customer Profile\n{criteria.icp_description or '(not specified)'}\n"
        f"{case_study}\n"
        f"## Firmographic data (from Apollo)\n{firmo}\n"
        f"## Company website content\n{website.text}\n\n"
        "Score business fit (Bucket B) and intent/timing signals (Bucket C) from 0-100. "
        "Be skeptical: list red flags honestly. Then call submit_lead_analysis."
    )


class OpenAIAnalystService(ILeadAnalystService):
    def __init__(self, client: AsyncOpenAI | None = None, model: str | None = None) -> None:
        self._client = client or AsyncOpenAI(api_key=settings.openai_api_key)
        self._model = model or settings.openai_model

    async def analyze(
        self,
        lead: Lead,
        website: WebsiteContent,
        criteria: QualificationCriteria,
    ) -> LeadAnalysis:
        # If we couldn't read the site, the analyst can't judge business fit.
        if not website.ok or not website.text:
            return LeadAnalysis(
                lead_id=lead.id,  # type: ignore[arg-type]
                fit_score=0.0,
                intent_score=0.0,
                business_model=None,
                matched_criteria=[],
                red_flags=["Website could not be fetched or had no readable content"],
                reasoning="No website content available for analysis; cannot assess business fit.",
            )

        prompt = _build_prompt(lead, website, criteria)
        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                max_tokens=1024,
                tools=[_ANALYSIS_TOOL],
                tool_choice={"type": "function", "function": {"name": "submit_lead_analysis"}},
                messages=[{"role": "user", "content": prompt}],
            )
        except Exception as exc:  # noqa: BLE001 — surface any SDK/API error uniformly
            raise AnalystError(f"OpenAI analysis failed for {lead.company_name}: {exc}") from exc

        payload = _extract_tool_input(response)
        return LeadAnalysis(
            lead_id=lead.id,  # type: ignore[arg-type]
            fit_score=float(payload.get("fit_score", 0)),
            intent_score=float(payload.get("intent_score", 0)),
            business_model=payload.get("business_model"),
            revenue_signal=payload.get("revenue_signal"),
            matched_criteria=payload.get("matched_criteria", []),
            red_flags=payload.get("red_flags", []),
            reasoning=payload.get("reasoning", ""),
        )


def _extract_tool_input(response) -> dict:
    try:
        tool_calls = response.choices[0].message.tool_calls
    except (AttributeError, IndexError) as exc:
        raise AnalystError("OpenAI response had no choices/message") from exc
    if not tool_calls:
        raise AnalystError("OpenAI did not return the expected function call")
    try:
        return json.loads(tool_calls[0].function.arguments)
    except (json.JSONDecodeError, AttributeError) as exc:
        raise AnalystError(f"OpenAI function arguments were not valid JSON: {exc}") from exc
