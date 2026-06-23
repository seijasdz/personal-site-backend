"""certifications badge image url

Revision ID: t0d1e2f3a4b5
Revises: s9c0d1e2f3a4
Create Date: 2026-06-17

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "t0d1e2f3a4b5"
down_revision: str | Sequence[str] | None = "s9c0d1e2f3a4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "certifications",
        sa.Column("badge_image_url", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("certifications", "badge_image_url")
