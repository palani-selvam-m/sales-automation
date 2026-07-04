"""add leads.source column

Revision ID: 0002
Revises: 0001
Create Date: 2026-07-04
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "leads",
        sa.Column("source", sa.String(16), nullable=False, server_default="apollo"),
    )


def downgrade() -> None:
    op.drop_column("leads", "source")
