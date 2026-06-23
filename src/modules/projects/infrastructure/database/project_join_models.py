from __future__ import annotations

from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from infra.database.base import Base


class ProjectTechnologyModel(Base):
    __tablename__ = "project_technologies"
    __table_args__ = (
        CheckConstraint(
            "display_order >= 0",
            name="ck_project_technologies_display_order",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("projects.id", ondelete="CASCADE"),
        primary_key=True,
    )
    technology_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("technologies.id"),
        primary_key=True,
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)


class ProjectRelatedProjectModel(Base):
    __tablename__ = "project_related_projects"
    __table_args__ = (
        CheckConstraint(
            "display_order >= 0",
            name="ck_project_related_projects_display_order",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("projects.id", ondelete="CASCADE"),
        primary_key=True,
    )
    related_project_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("projects.id"),
        primary_key=True,
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)


class ProjectGalleryMediaModel(Base):
    __tablename__ = "project_gallery_media"
    __table_args__ = (
        CheckConstraint(
            "display_order >= 0",
            name="ck_project_gallery_media_display_order",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("projects.id", ondelete="CASCADE"),
        primary_key=True,
    )
    media_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("media_assets.id"),
        primary_key=True,
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
