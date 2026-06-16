"""restore publish_at on architecture and ai showcase entries

Revision ID: m3c4d5e6f7a8
Revises: l2b3c4d5e6f7
Create Date: 2026-06-15

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "m3c4d5e6f7a8"
down_revision: str | Sequence[str] | None = "l2b3c4d5e6f7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "architecture_entries",
        sa.Column("publish_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "ai_showcase_entries",
        sa.Column("publish_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "ix_architecture_entries_publish_at",
        "architecture_entries",
        ["publish_at"],
    )
    op.create_index(
        "ix_ai_showcase_entries_publish_at",
        "ai_showcase_entries",
        ["publish_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_ai_showcase_entries_publish_at",
        table_name="ai_showcase_entries",
    )
    op.drop_index(
        "ix_architecture_entries_publish_at",
        table_name="architecture_entries",
    )
    op.drop_column("ai_showcase_entries", "publish_at")
    op.drop_column("architecture_entries", "publish_at")
