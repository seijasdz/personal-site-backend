"""remove architecture tables

Revision ID: w3a4b5c6d7e8
Revises: v2f3a4b5c6d7
Create Date: 2026-06-28

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR

revision: str = "w3a4b5c6d7e8"
down_revision: str | Sequence[str] | None = "v2f3a4b5c6d7"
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
    op.drop_index(
        "ix_architecture_related_entries_related_entry_id",
        table_name="architecture_related_entries",
    )
    op.drop_index(
        "ix_architecture_related_entries_architecture_entry_id",
        table_name="architecture_related_entries",
    )
    op.drop_table("architecture_related_entries")

    op.drop_index(
        "ix_architecture_entry_technologies_technology_id",
        table_name="architecture_entry_technologies",
    )
    op.drop_index(
        "ix_architecture_entry_technologies_architecture_entry_id",
        table_name="architecture_entry_technologies",
    )
    op.drop_table("architecture_entry_technologies")

    op.drop_index(
        "ix_architecture_entries_publish_at",
        table_name="architecture_entries",
    )
    op.drop_index(
        "ix_architecture_entries_search_vector",
        table_name="architecture_entries",
    )
    op.drop_index(
        "ix_architecture_entries_created_at",
        table_name="architecture_entries",
    )
    op.drop_index(
        "ix_architecture_entries_is_featured",
        table_name="architecture_entries",
    )
    op.drop_index(
        "ix_architecture_entries_publication_status",
        table_name="architecture_entries",
    )
    op.drop_table("architecture_entries")


def downgrade() -> None:
    op.create_table(
        "architecture_entries",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("publication_status", publication_status_enum, nullable=False),
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("publish_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("seo_meta", JSONB(), nullable=False),
        sa.Column("cover_media_id", sa.Uuid(), nullable=True),
        sa.Column("search_vector", TSVECTOR(), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["cover_media_id"], ["media_assets.id"]),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index(
        "ix_architecture_entries_publication_status",
        "architecture_entries",
        ["publication_status"],
        unique=False,
    )
    op.create_index(
        "ix_architecture_entries_is_featured",
        "architecture_entries",
        ["is_featured"],
        unique=False,
    )
    op.create_index(
        "ix_architecture_entries_created_at",
        "architecture_entries",
        ["created_at"],
        unique=False,
    )
    op.create_index(
        "ix_architecture_entries_search_vector",
        "architecture_entries",
        ["search_vector"],
        unique=False,
        postgresql_using="gin",
    )
    op.create_index(
        "ix_architecture_entries_publish_at",
        "architecture_entries",
        ["publish_at"],
    )

    op.create_table(
        "architecture_entry_technologies",
        sa.Column("architecture_entry_id", sa.Uuid(), nullable=False),
        sa.Column("technology_id", sa.Uuid(), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "display_order >= 0",
            name="ck_architecture_entry_technologies_display_order",
        ),
        sa.ForeignKeyConstraint(
            ["architecture_entry_id"],
            ["architecture_entries.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["technology_id"], ["technologies.id"]),
        sa.PrimaryKeyConstraint("architecture_entry_id", "technology_id"),
    )
    op.create_index(
        "ix_architecture_entry_technologies_architecture_entry_id",
        "architecture_entry_technologies",
        ["architecture_entry_id"],
        unique=False,
    )
    op.create_index(
        "ix_architecture_entry_technologies_technology_id",
        "architecture_entry_technologies",
        ["technology_id"],
        unique=False,
    )

    op.create_table(
        "architecture_related_entries",
        sa.Column("architecture_entry_id", sa.Uuid(), nullable=False),
        sa.Column("related_entry_id", sa.Uuid(), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "display_order >= 0",
            name="ck_architecture_related_entries_display_order",
        ),
        sa.ForeignKeyConstraint(
            ["architecture_entry_id"],
            ["architecture_entries.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["related_entry_id"], ["architecture_entries.id"]),
        sa.PrimaryKeyConstraint("architecture_entry_id", "related_entry_id"),
    )
    op.create_index(
        "ix_architecture_related_entries_architecture_entry_id",
        "architecture_related_entries",
        ["architecture_entry_id"],
        unique=False,
    )
    op.create_index(
        "ix_architecture_related_entries_related_entry_id",
        "architecture_related_entries",
        ["related_entry_id"],
        unique=False,
    )
