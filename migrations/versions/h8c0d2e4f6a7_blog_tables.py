"""blog tables

Revision ID: h8c0d2e4f6a7
Revises: g7b9c1d3e5f6
Create Date: 2026-06-15

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR

revision: str = "h8c0d2e4f6a7"
down_revision: str | Sequence[str] | None = "g7b9c1d3e5f6"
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
    op.create_table(
        "blog_categories",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )

    op.create_table(
        "blog_tags",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )

    op.create_table(
        "blog_posts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("excerpt", sa.Text(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("reading_time", sa.Integer(), nullable=False),
        sa.Column("publication_status", publication_status_enum, nullable=False),
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("publish_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("seo_meta", JSONB(), nullable=False),
        sa.Column("cover_media_id", sa.Uuid(), nullable=True),
        sa.Column("search_vector", TSVECTOR(), nullable=True),
        sa.Column("category_id", sa.Uuid(), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("reading_time >= 0", name="ck_blog_posts_reading_time"),
        sa.ForeignKeyConstraint(["category_id"], ["blog_categories.id"]),
        sa.ForeignKeyConstraint(["cover_media_id"], ["media_assets.id"]),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index(
        "ix_blog_posts_category_id",
        "blog_posts",
        ["category_id"],
        unique=False,
    )
    op.create_index(
        "ix_blog_posts_publication_status",
        "blog_posts",
        ["publication_status"],
        unique=False,
    )
    op.create_index(
        "ix_blog_posts_is_featured",
        "blog_posts",
        ["is_featured"],
        unique=False,
    )
    op.create_index(
        "ix_blog_posts_publish_at",
        "blog_posts",
        ["publish_at"],
        unique=False,
    )
    op.create_index(
        "ix_blog_posts_created_at",
        "blog_posts",
        ["created_at"],
        unique=False,
    )
    op.create_index(
        "ix_blog_posts_search_vector",
        "blog_posts",
        ["search_vector"],
        unique=False,
        postgresql_using="gin",
    )

    op.create_table(
        "blog_post_tags",
        sa.Column("blog_post_id", sa.Uuid(), nullable=False),
        sa.Column("tag_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["blog_post_id"],
            ["blog_posts.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["tag_id"], ["blog_tags.id"]),
        sa.PrimaryKeyConstraint("blog_post_id", "tag_id"),
    )
    op.create_index(
        "ix_blog_post_tags_blog_post_id",
        "blog_post_tags",
        ["blog_post_id"],
        unique=False,
    )
    op.create_index(
        "ix_blog_post_tags_tag_id",
        "blog_post_tags",
        ["tag_id"],
        unique=False,
    )

    op.create_table(
        "blog_post_technologies",
        sa.Column("blog_post_id", sa.Uuid(), nullable=False),
        sa.Column("technology_id", sa.Uuid(), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "display_order >= 0",
            name="ck_blog_post_technologies_display_order",
        ),
        sa.ForeignKeyConstraint(
            ["blog_post_id"],
            ["blog_posts.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["technology_id"], ["technologies.id"]),
        sa.PrimaryKeyConstraint("blog_post_id", "technology_id"),
    )
    op.create_index(
        "ix_blog_post_technologies_blog_post_id",
        "blog_post_technologies",
        ["blog_post_id"],
        unique=False,
    )
    op.create_index(
        "ix_blog_post_technologies_technology_id",
        "blog_post_technologies",
        ["technology_id"],
        unique=False,
    )

    op.create_table(
        "blog_post_related_posts",
        sa.Column("blog_post_id", sa.Uuid(), nullable=False),
        sa.Column("related_post_id", sa.Uuid(), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "display_order >= 0",
            name="ck_blog_post_related_posts_display_order",
        ),
        sa.ForeignKeyConstraint(
            ["blog_post_id"],
            ["blog_posts.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["related_post_id"], ["blog_posts.id"]),
        sa.PrimaryKeyConstraint("blog_post_id", "related_post_id"),
    )
    op.create_index(
        "ix_blog_post_related_posts_blog_post_id",
        "blog_post_related_posts",
        ["blog_post_id"],
        unique=False,
    )
    op.create_index(
        "ix_blog_post_related_posts_related_post_id",
        "blog_post_related_posts",
        ["related_post_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_blog_post_related_posts_related_post_id",
        table_name="blog_post_related_posts",
    )
    op.drop_index(
        "ix_blog_post_related_posts_blog_post_id",
        table_name="blog_post_related_posts",
    )
    op.drop_table("blog_post_related_posts")

    op.drop_index(
        "ix_blog_post_technologies_technology_id",
        table_name="blog_post_technologies",
    )
    op.drop_index(
        "ix_blog_post_technologies_blog_post_id",
        table_name="blog_post_technologies",
    )
    op.drop_table("blog_post_technologies")

    op.drop_index("ix_blog_post_tags_tag_id", table_name="blog_post_tags")
    op.drop_index("ix_blog_post_tags_blog_post_id", table_name="blog_post_tags")
    op.drop_table("blog_post_tags")

    op.drop_index("ix_blog_posts_search_vector", table_name="blog_posts")
    op.drop_index("ix_blog_posts_created_at", table_name="blog_posts")
    op.drop_index("ix_blog_posts_publish_at", table_name="blog_posts")
    op.drop_index("ix_blog_posts_is_featured", table_name="blog_posts")
    op.drop_index("ix_blog_posts_publication_status", table_name="blog_posts")
    op.drop_index("ix_blog_posts_category_id", table_name="blog_posts")
    op.drop_table("blog_posts")

    op.drop_table("blog_tags")
    op.drop_table("blog_categories")
