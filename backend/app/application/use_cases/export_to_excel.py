"""Use case: export qualified + review leads to an Excel workbook."""
from __future__ import annotations

from pathlib import Path
from uuid import UUID

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from app.core.config import settings
from app.core.logging import get_logger
from app.domain.interfaces.repositories.lead_repository import ILeadRepository
from app.domain.value_objects.qualification_tier import QualificationTier

logger = get_logger(__name__)

_HEADERS = [
    "Company", "Domain", "Contact", "Title", "Email", "Phone", "LinkedIn",
    "Revenue", "Headcount", "Industry", "Location",
    "Tier", "Final Score", "Fit", "Intent", "Business Model",
    "Matched Criteria", "Red Flags", "Reasoning",
]

_TIER_FILL = {
    QualificationTier.QUALIFIED: PatternFill("solid", fgColor="C6EFCE"),
    QualificationTier.REVIEW: PatternFill("solid", fgColor="FFEB9C"),
}


class ExportToExcelUseCase:
    def __init__(self, lead_repo: ILeadRepository, export_dir: str | None = None) -> None:
        self._leads = lead_repo
        self._export_dir = Path(export_dir or settings.export_dir)

    async def execute(self, campaign_id: UUID) -> Path:
        self._export_dir.mkdir(parents=True, exist_ok=True)
        path = self._export_dir / f"campaign_{campaign_id}.xlsx"

        wb = Workbook()
        ws = wb.active
        ws.title = "Qualified Leads"

        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill("solid", fgColor="1F4E78")
        for col, name in enumerate(_HEADERS, start=1):
            cell = ws.cell(row=1, column=col, value=name)
            cell.font = header_font
            cell.fill = header_fill

        # Export QUALIFIED first, then REVIEW. Rejected leads are not exported.
        row = 2
        for tier in (QualificationTier.QUALIFIED, QualificationTier.REVIEW):
            leads = await self._leads.list_by_campaign(campaign_id, tier=tier, limit=10_000)
            for lead in leads:
                analysis = await self._leads.get_analysis(lead.id) if lead.id else None
                contact = lead.reachable_contacts[0] if lead.reachable_contacts else (
                    lead.contacts[0] if lead.contacts else None
                )
                values = [
                    lead.company_name,
                    lead.domain or "",
                    contact.name if contact else "",
                    contact.title if contact else "",
                    contact.email if contact else "",
                    contact.phone if contact else "",
                    contact.linkedin_url if contact else "",
                    lead.revenue or "",
                    lead.headcount or "",
                    lead.industry or "",
                    lead.location or "",
                    tier.value,
                    analysis.final_score if analysis else "",
                    analysis.fit_score if analysis else "",
                    analysis.intent_score if analysis else "",
                    analysis.business_model if analysis else "",
                    "; ".join(analysis.matched_criteria) if analysis else "",
                    "; ".join(analysis.red_flags) if analysis else "",
                    analysis.reasoning if analysis else "",
                ]
                for col, value in enumerate(values, start=1):
                    cell = ws.cell(row=row, column=col, value=value)
                    if tier in _TIER_FILL and col == 12:  # Tier column
                        cell.fill = _TIER_FILL[tier]
                row += 1

        # Reasonable column widths.
        for col in range(1, len(_HEADERS) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 20
        ws.freeze_panes = "A2"

        wb.save(path)
        logger.info("Exported %d rows to %s", row - 2, path)
        return path
