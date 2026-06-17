from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    Uuid,
)
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column

from infra.database.base import Base
from shared.domain.enums.publication_status import PublicationStatus


class BlogPostModel(Base):
    __tablename__ = "blog_posts"
    __table_args__ = (
        CheckConstraint("reading_time >= 0", name="ck_blog_posts_reading_time"),
        Index("ix_blog_posts_category_id", "category_id"),
        Index("ix_blog_posts_publication_status", "publication_status"),
        Index("ix_blog_posts_is_featured", "is_featured"),
        Index("ix_blog_posts_publish_at", "publish_at"),
        Index("ix_blog_posts_created_at", "created_at"),
        Index("ix_blog_posts_search_vector", "search_vector", postgresql_using="gin"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    excerpt: Mapped[str] = mapped_column(Text, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    reading_time: Mapped[int] = mapped_column(Integer, nullable=False)
    publication_status: Mapped[PublicationStatus] = mapped_column(
        Enum(
            PublicationStatus,
            name="publication_status_enum",
            native_enum=True,
            values_callable=lambda enum: [member.value for member in enum],
        ),
        nullable=False,
    )
    is_featured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    publish_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    seo_meta: Mapped[dict] = mapped_column(JSONB, nullable=False)
    cover_media_id: Mapped[UUID | None] = mapped_column(Uuid, nullable=True)
    search_vector: Mapped[str | None] = mapped_column(TSVECTOR, nullable=True)
    category_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("blog_categories.id", ondelete="CASCADE"),
        nullable=False,
    )
    created_by: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    updated_by: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
