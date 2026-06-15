"""projects tables

Revision ID: g7b9c1d3e5f6
Revises: f6a8b0c2d4e5
Create Date: 2026-06-15

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR

revision: str = "g7b9c1d3e5f6"
down_revision: str | Sequence[str] | None = "f6a8b0c2d4e5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

publication_status_enum = postgresql.ENUM(
    "draft",
    "published",
    "archived",
    name="publication_status_enum",
    create_type=False,
)

project_type_enum = postgresql.ENUM(
    "personal",
    "professional",
    "open_source",
    "experimental",
    "research",
    name="project_type_enum",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    publication_status_enum.create(bind, checkfirst=True)
    project_type_enum.create(bind, checkfirst=True)

    op.create_table(
        "projects",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("project_type", project_type_enum, nullable=False),
        sa.Column("publication_status", publication_status_enum, nullable=False),
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("publish_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("seo_meta", JSONB(), nullable=False),
        sa.Column("cover_media_id", sa.Uuid(), nullable=True),
        sa.Column("links", JSONB(), nullable=False, server_default="[]"),
        sa.Column("metrics", JSONB(), nullable=False, server_default="[]"),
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
        "ix_projects_publication_status",
        "projects",
        ["publication_status"],
        unique=False,
    )
    op.create_index(
        "ix_projects_is_featured",
        "projects",
        ["is_featured"],
        unique=False,
    )
    op.create_index(
        "ix_projects_publish_at",
        "projects",
        ["publish_at"],
        unique=False,
    )
    op.create_index(
        "ix_projects_created_at",
        "projects",
        ["created_at"],
        unique=False,
    )
    op.create_index(
        "ix_projects_search_vector",
        "projects",
        ["search_vector"],
        unique=False,
        postgresql_using="gin",
    )

    op.create_table(
        "project_technologies",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("technology_id", sa.Uuid(), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "display_order >= 0",
            name="ck_project_technologies_display_order",
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["technology_id"], ["technologies.id"]),
        sa.PrimaryKeyConstraint("project_id", "technology_id"),
    )
    op.create_index(
        "ix_project_technologies_project_id",
        "project_technologies",
        ["project_id"],
        unique=False,
    )
    op.create_index(
        "ix_project_technologies_technology_id",
        "project_technologies",
        ["technology_id"],
        unique=False,
    )

    op.create_table(
        "project_related_projects",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("related_project_id", sa.Uuid(), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "display_order >= 0",
            name="ck_project_related_projects_display_order",
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["related_project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("project_id", "related_project_id"),
    )
    op.create_index(
        "ix_project_related_projects_project_id",
        "project_related_projects",
        ["project_id"],
        unique=False,
    )
    op.create_index(
        "ix_project_related_projects_related_project_id",
        "project_related_projects",
        ["related_project_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_project_related_projects_related_project_id",
        table_name="project_related_projects",
    )
    op.drop_index(
        "ix_project_related_projects_project_id",
        table_name="project_related_projects",
    )
    op.drop_table("project_related_projects")

    op.drop_index("ix_project_technologies_technology_id", table_name="project_technologies")
    op.drop_index("ix_project_technologies_project_id", table_name="project_technologies")
    op.drop_table("project_technologies")

    op.drop_index("ix_projects_search_vector", table_name="projects")
    op.drop_index("ix_projects_created_at", table_name="projects")
    op.drop_index("ix_projects_publish_at", table_name="projects")
    op.drop_index("ix_projects_is_featured", table_name="projects")
    op.drop_index("ix_projects_publication_status", table_name="projects")
    op.drop_table("projects")

    bind = op.get_bind()
    project_type_enum.drop(bind, checkfirst=True)
    publication_status_enum.drop(bind, checkfirst=True)
