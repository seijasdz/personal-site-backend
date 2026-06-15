"""technologies table

Revision ID: c3d5e7f9a1b2
Revises: b2c4d6e8f0a1
Create Date: 2026-06-15

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c3d5e7f9a1b2"
down_revision: str | Sequence[str] | None = "b2c4d6e8f0a1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TECHNOLOGY_CATEGORY_ENUM = sa.Enum(
    "language",
    "framework",
    "database",
    "cloud",
    "ai",
    "devops",
    "tool",
    name="technology_category_enum",
)


def upgrade() -> None:
    bind = op.get_bind()
    TECHNOLOGY_CATEGORY_ENUM.create(bind, checkfirst=True)

    op.create_table(
        "technologies",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("website", sa.Text(), nullable=True),
        sa.Column("category", TECHNOLOGY_CATEGORY_ENUM, nullable=False),
        sa.Column("icon_media_id", sa.Uuid(), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["icon_media_id"], ["media_assets.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index(
        "ix_technologies_category",
        "technologies",
        ["category"],
        unique=False,
    )
    op.create_index(
        "ix_technologies_created_at",
        "technologies",
        ["created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_technologies_created_at", table_name="technologies")
    op.drop_index("ix_technologies_category", table_name="technologies")
    op.drop_table("technologies")

    bind = op.get_bind()
    TECHNOLOGY_CATEGORY_ENUM.drop(bind, checkfirst=True)
