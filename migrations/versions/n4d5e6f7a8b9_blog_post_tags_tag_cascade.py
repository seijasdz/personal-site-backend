"""blog post tags cascade on tag delete

Revision ID: n4d5e6f7a8b9
Revises: m3c4d5e6f7a8
Create Date: 2026-06-16

"""

from collections.abc import Sequence

from alembic import op

revision: str = "n4d5e6f7a8b9"
down_revision: str | Sequence[str] | None = "m3c4d5e6f7a8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_TAG_FK_NAME = "blog_post_tags_tag_id_fkey"


def upgrade() -> None:
    op.drop_constraint(_TAG_FK_NAME, "blog_post_tags", type_="foreignkey")
    op.create_foreign_key(
        _TAG_FK_NAME,
        "blog_post_tags",
        "blog_tags",
        ["tag_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint(_TAG_FK_NAME, "blog_post_tags", type_="foreignkey")
    op.create_foreign_key(
        _TAG_FK_NAME,
        "blog_post_tags",
        "blog_tags",
        ["tag_id"],
        ["id"],
    )
