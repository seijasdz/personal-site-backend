"""site settings owner media id

Revision ID: q7a8b9c0d1e2
Revises: p6f7a8b9c0d1
Create Date: 2026-06-17

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "q7a8b9c0d1e2"
down_revision: str | Sequence[str] | None = "p6f7a8b9c0d1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "site_settings",
        sa.Column("site_owner_media_id", sa.Uuid(), nullable=True),
    )
    op.create_foreign_key(
        "site_settings_site_owner_media_id_fkey",
        "site_settings",
        "media_assets",
        ["site_owner_media_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "site_settings_site_owner_media_id_fkey",
        "site_settings",
        type_="foreignkey",
    )
    op.drop_column("site_settings", "site_owner_media_id")
