"""initial schema: campaigns, leads, contacts, analyses

Revision ID: 0001
Revises:
Create Date: 2026-07-03
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "campaigns",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("status", sa.String(32), nullable=False, server_default="pending"),
        sa.Column("error", sa.String(), nullable=True),
        sa.Column("icp_filter", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("criteria", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("total_leads", sa.Integer(), server_default="0"),
        sa.Column("prefiltered_leads", sa.Integer(), server_default="0"),
        sa.Column("analyzed_leads", sa.Integer(), server_default="0"),
        sa.Column("qualified_leads", sa.Integer(), server_default="0"),
        sa.Column("review_leads", sa.Integer(), server_default="0"),
        sa.Column("rejected_leads", sa.Integer(), server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "leads",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("company_name", sa.String(512), nullable=False),
        sa.Column("domain", sa.String(255), nullable=True),
        sa.Column("website_url", sa.String(1024), nullable=True),
        sa.Column("revenue", sa.Float(), nullable=True),
        sa.Column("headcount", sa.Integer(), nullable=True),
        sa.Column("industry", sa.String(255), nullable=True),
        sa.Column("location", sa.String(255), nullable=True),
        sa.Column("founded_year", sa.Integer(), nullable=True),
        sa.Column("apollo_organization_id", sa.String(64), nullable=True),
        sa.Column("stage", sa.String(32), nullable=False, server_default="raw"),
        sa.Column("prefilter_reason", sa.String(), nullable=True),
        sa.Column("raw_context", postgresql.JSONB(), nullable=False, server_default="{}"),
    )
    op.create_index("ix_leads_campaign_id", "leads", ["campaign_id"])
    op.create_index("ix_leads_domain", "leads", ["domain"])
    op.create_index("ix_leads_stage", "leads", ["stage"])

    op.create_table(
        "contacts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("leads.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("title", sa.String(255), nullable=True),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("phone", sa.String(64), nullable=True),
        sa.Column("linkedin_url", sa.String(512), nullable=True),
        sa.Column("seniority", sa.String(64), nullable=True),
        sa.Column("email_verified", sa.Boolean(), server_default=sa.false()),
    )
    op.create_index("ix_contacts_lead_id", "contacts", ["lead_id"])

    op.create_table(
        "analyses",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("fit_score", sa.Float(), server_default="0"),
        sa.Column("intent_score", sa.Float(), server_default="0"),
        sa.Column("firmographic_score", sa.Float(), server_default="0"),
        sa.Column("reachability_score", sa.Float(), server_default="0"),
        sa.Column("final_score", sa.Float(), server_default="0"),
        sa.Column("tier", sa.String(16), server_default="rejected"),
        sa.Column("business_model", sa.String(32), nullable=True),
        sa.Column("revenue_signal", sa.String(), nullable=True),
        sa.Column("reasoning", sa.String(), server_default=""),
        sa.Column("matched_criteria", postgresql.JSONB(), server_default="[]"),
        sa.Column("red_flags", postgresql.JSONB(), server_default="[]"),
    )
    op.create_index("ix_analyses_lead_id", "analyses", ["lead_id"])
    op.create_index("ix_analyses_final_score", "analyses", ["final_score"])
    op.create_index("ix_analyses_tier", "analyses", ["tier"])


def downgrade() -> None:
    op.drop_table("analyses")
    op.drop_table("contacts")
    op.drop_table("leads")
    op.drop_table("campaigns")
