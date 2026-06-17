from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, String, Text, Uuid
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from infra.database.base import Base


class SiteSettingsModel(Base):
    __tablename__ = "site_settings"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    site_name: Mapped[str] = mapped_column(String(255), nullable=False)
    site_description: Mapped[str] = mapped_column(Text, nullable=False)
    site_url: Mapped[str] = mapped_column(Text, nullable=False)
    logo_media_id: Mapped[UUID | None] = mapped_column(Uuid, nullable=True)
    site_owner_media_id: Mapped[UUID | None] = mapped_column(Uuid, nullable=True)
    owner_links: Mapped[dict] = mapped_column(JSONB, nullable=False)
    default_seo: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )


class HomeConfigModel(Base):
    __tablename__ = "home_config"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    hero_title: Mapped[str] = mapped_column(String(255), nullable=False)
    hero_subtitle: Mapped[str] = mapped_column(Text, nullable=False)
    hero_primary_cta: Mapped[dict] = mapped_column(JSONB, nullable=False)
    hero_secondary_cta: Mapped[dict] = mapped_column(JSONB, nullable=False)
    featured_projects_limit: Mapped[int] = mapped_column(nullable=False)
    featured_posts_limit: Mapped[int] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
