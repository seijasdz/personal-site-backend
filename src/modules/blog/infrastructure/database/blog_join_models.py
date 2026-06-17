from __future__ import annotations

from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from infra.database.base import Base


class BlogPostTagModel(Base):
    __tablename__ = "blog_post_tags"

    blog_post_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("blog_posts.id", ondelete="CASCADE"),
        primary_key=True,
    )
    tag_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("blog_tags.id", ondelete="CASCADE"),
        primary_key=True,
    )


class BlogPostTechnologyModel(Base):
    __tablename__ = "blog_post_technologies"
    __table_args__ = (
        CheckConstraint(
            "display_order >= 0",
            name="ck_blog_post_technologies_display_order",
        ),
    )

    blog_post_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("blog_posts.id", ondelete="CASCADE"),
        primary_key=True,
    )
    technology_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("technologies.id"),
        primary_key=True,
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)


class BlogPostRelatedPostModel(Base):
    __tablename__ = "blog_post_related_posts"
    __table_args__ = (
        CheckConstraint(
            "display_order >= 0",
            name="ck_blog_post_related_posts_display_order",
        ),
    )

    blog_post_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("blog_posts.id", ondelete="CASCADE"),
        primary_key=True,
    )
    related_post_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("blog_posts.id"),
        primary_key=True,
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
