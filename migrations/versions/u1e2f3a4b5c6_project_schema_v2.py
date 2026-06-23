"""Project Schema V2 migration.

Adds case-study fields to projects and a gallery media join table.

Existing rows are preserved:
- snapshot defaults to []
- challenge, solution, outcome, architecture_notes default to NULL
- gallery media starts empty (no join rows)
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "u1e2f3a4b5c6"
down_revision: str | None = "t0d1e2f3a4b5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "projects",
        sa.Column("snapshot", JSONB(), nullable=False, server_default="[]"),
    )
    op.add_column("projects", sa.Column("challenge", sa.Text(), nullable=True))
    op.add_column("projects", sa.Column("solution", sa.Text(), nullable=True))
    op.add_column("projects", sa.Column("outcome", sa.Text(), nullable=True))
    op.add_column(
        "projects",
        sa.Column("architecture_notes", sa.Text(), nullable=True),
    )

    op.create_table(
        "project_gallery_media",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("media_id", sa.Uuid(), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "display_order >= 0",
            name="ck_project_gallery_media_display_order",
        ),
        sa.ForeignKeyConstraint(["media_id"], ["media_assets.id"]),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("project_id", "media_id"),
    )
    op.create_index(
        "ix_project_gallery_media_project_id",
        "project_gallery_media",
        ["project_id"],
    )
    op.create_index(
        "ix_project_gallery_media_media_id",
        "project_gallery_media",
        ["media_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_project_gallery_media_media_id", table_name="project_gallery_media")
    op.drop_index("ix_project_gallery_media_project_id", table_name="project_gallery_media")
    op.drop_table("project_gallery_media")
    op.drop_column("projects", "architecture_notes")
    op.drop_column("projects", "outcome")
    op.drop_column("projects", "solution")
    op.drop_column("projects", "challenge")
    op.drop_column("projects", "snapshot")
