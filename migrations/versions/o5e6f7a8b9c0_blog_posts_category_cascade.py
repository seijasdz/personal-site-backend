"""blog posts cascade on category delete

Revision ID: o5e6f7a8b9c0
Revises: n4d5e6f7a8b9
Create Date: 2026-06-16

"""

from collections.abc import Sequence

from alembic import op

revision: str = "o5e6f7a8b9c0"
down_revision: str | Sequence[str] | None = "n4d5e6f7a8b9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_CATEGORY_FK_NAME = "blog_posts_category_id_fkey"


def upgrade() -> None:
    op.drop_constraint(_CATEGORY_FK_NAME, "blog_posts", type_="foreignkey")
    op.create_foreign_key(
        _CATEGORY_FK_NAME,
        "blog_posts",
        "blog_categories",
        ["category_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint(_CATEGORY_FK_NAME, "blog_posts", type_="foreignkey")
    op.create_foreign_key(
        _CATEGORY_FK_NAME,
        "blog_posts",
        "blog_categories",
        ["category_id"],
        ["id"],
    )
