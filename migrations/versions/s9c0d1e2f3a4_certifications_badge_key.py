"""certifications badge key

Revision ID: s9c0d1e2f3a4
Revises: r8b9c0d1e2f3
Create Date: 2026-06-17

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "s9c0d1e2f3a4"
down_revision: str | Sequence[str] | None = "r8b9c0d1e2f3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "certifications",
        sa.Column("badge_key", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("certifications", "badge_key")
