from datetime import UTC, datetime
from uuid import UUID, uuid4

from core.uuid7 import uuid7
from modules.projects.domain.entities.project import Project
from modules.projects.domain.value_objects.project_gallery_media_link import (
    ProjectGalleryMediaLink,
)
from modules.projects.domain.value_objects.project_link import ProjectLink
from modules.projects.domain.value_objects.project_metric import ProjectMetric
from modules.projects.domain.value_objects.project_related_project_link import (
    ProjectRelatedProjectLink,
)
from modules.projects.domain.value_objects.project_snapshot_item import (
    ProjectSnapshotItem,
)
from modules.projects.domain.value_objects.project_technology_link import (
    ProjectTechnologyLink,
)
from shared.domain.enums.project_type import ProjectType
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


class ProjectFactory:
    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        title: str = "Portfolio Platform",
        slug: str = "portfolio-platform",
        summary: str = "A portfolio backend platform.",
        description: str = "Detailed project description.",
        project_type: ProjectType = ProjectType.PROFESSIONAL,
        publication_status: PublicationStatus = PublicationStatus.DRAFT,
        is_featured: bool = False,
        publish_at: datetime | None = None,
        seo_meta: SeoMeta | None = None,
        cover_media_id: UUID | None = None,
        links: list[ProjectLink] | None = None,
        metrics: list[ProjectMetric] | None = None,
        gallery_media: list[ProjectGalleryMediaLink] | None = None,
        snapshot: list[ProjectSnapshotItem] | None = None,
        challenge: str | None = None,
        solution: str | None = None,
        outcome: str | None = None,
        architecture_notes: str | None = None,
        technologies: list[ProjectTechnologyLink] | None = None,
        related_projects: list[ProjectRelatedProjectLink] | None = None,
        created_by: UUID | None = None,
        updated_by: UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        deleted_at: datetime | None = None,
    ) -> Project:
        actor_id = created_by or uuid4()
        now = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return Project(
            id=id or uuid7(),
            title=title,
            slug=slug,
            summary=summary,
            description=description,
            project_type=project_type,
            publication_status=publication_status,
            is_featured=is_featured,
            publish_at=publish_at,
            seo_meta=seo_meta or SeoMeta(),
            cover_media_id=cover_media_id,
            links=links or [],
            metrics=metrics or [],
            gallery_media=gallery_media or [],
            snapshot=snapshot or [],
            challenge=challenge,
            solution=solution,
            outcome=outcome,
            architecture_notes=architecture_notes,
            technologies=technologies or [],
            related_projects=related_projects or [],
            created_by=actor_id,
            updated_by=updated_by or actor_id,
            created_at=now,
            updated_at=updated_at or now,
            deleted_at=deleted_at,
        )

    @staticmethod
    def create_draft(**kwargs) -> Project:
        return ProjectFactory.create(**kwargs)

    @staticmethod
    def create_published(
        *,
        publication_status: PublicationStatus = PublicationStatus.PUBLISHED,
        **kwargs: object,
    ) -> Project:
        return ProjectFactory.create(
            publication_status=publication_status,
            **kwargs,  # type: ignore[arg-type]
        )
