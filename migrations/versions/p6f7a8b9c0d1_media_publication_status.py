"""media publication status

Revision ID: p6f7a8b9c0d1
Revises: o5e6f7a8b9c0
Create Date: 2026-06-17

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "p6f7a8b9c0d1"
down_revision: str | Sequence[str] | None = "o5e6f7a8b9c0"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

publication_status_enum = postgresql.ENUM(
    "draft",
    "published",
    "archived",
    name="publication_status_enum",
    create_type=False,
)


def upgrade() -> None:
    op.add_column(
        "media_assets",
        sa.Column(
            "publication_status",
            publication_status_enum,
            nullable=False,
            server_default="published",
        ),
    )
    op.create_index(
        "ix_media_assets_publication_status",
        "media_assets",
        ["publication_status"],
        unique=False,
    )
    op.alter_column(
        "media_assets",
        "publication_status",
        server_default=None,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_media_assets_publication_status",
        table_name="media_assets",
    )
    op.drop_column("media_assets", "publication_status")
