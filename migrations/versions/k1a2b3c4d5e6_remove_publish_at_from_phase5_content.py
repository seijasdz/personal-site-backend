"""remove publish_at from phase5 content tables

Revision ID: k1a2b3c4d5e6
Revises: j0a1b2c3d4e5
Create Date: 2026-06-15

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "k1a2b3c4d5e6"
down_revision: str | Sequence[str] | None = "j0a1b2c3d4e5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_column("architecture_entries", "publish_at")
    op.drop_column("ai_showcase_entries", "publish_at")


def downgrade() -> None:
    op.add_column(
        "architecture_entries",
        sa.Column("publish_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "ai_showcase_entries",
        sa.Column("publish_at", sa.DateTime(timezone=True), nullable=True),
    )
