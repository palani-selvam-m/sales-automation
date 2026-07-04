"""Lead ORM model."""
from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.database import Base


class LeadModel(Base):
    __tablename__ = "leads"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    campaign_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"), index=True
    )

    company_name: Mapped[str] = mapped_column(String(512), nullable=False)
    domain: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    website_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    revenue: Mapped[float | None] = mapped_column(Float, nullable=True)
    headcount: Mapped[int | None] = mapped_column(Integer, nullable=True)
    industry: Mapped[str | None] = mapped_column(String(255), nullable=True)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    founded_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    apollo_organization_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source: Mapped[str] = mapped_column(String(16), nullable=False, default="apollo")

    stage: Mapped[str] = mapped_column(String(32), nullable=False, default="raw", index=True)
    prefilter_reason: Mapped[str | None] = mapped_column(String, nullable=True)
    raw_context: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    contacts: Mapped[list["ContactModel"]] = relationship(  # noqa: F821
        back_populates="lead", cascade="all, delete-orphan", lazy="selectin"
    )
    analysis: Mapped["AnalysisModel | None"] = relationship(  # noqa: F821
        back_populates="lead", cascade="all, delete-orphan", uselist=False, lazy="selectin"
    )
