from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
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


class ArchitectureEntryModel(Base):
    __tablename__ = "architecture_entries"
    __table_args__ = (
        Index("ix_architecture_entries_publication_status", "publication_status"),
        Index("ix_architecture_entries_publish_at", "publish_at"),
        Index("ix_architecture_entries_is_featured", "is_featured"),
        Index("ix_architecture_entries_created_at", "created_at"),
        Index(
            "ix_architecture_entries_search_vector",
            "search_vector",
            postgresql_using="gin",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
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


class ArchitectureEntryTechnologyModel(Base):
    __tablename__ = "architecture_entry_technologies"
    __table_args__ = (
        CheckConstraint(
            "display_order >= 0",
            name="ck_architecture_entry_technologies_display_order",
        ),
    )

    architecture_entry_id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    technology_id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)


class ArchitectureRelatedEntryModel(Base):
    __tablename__ = "architecture_related_entries"
    __table_args__ = (
        CheckConstraint(
            "display_order >= 0",
            name="ck_architecture_related_entries_display_order",
        ),
    )

    architecture_entry_id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    related_entry_id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
