from datetime import UTC, datetime
from uuid import UUID, uuid4

from core.uuid7 import uuid7
from modules.architecture.domain.entities.architecture_entry import ArchitectureEntry
from modules.architecture.domain.value_objects.architecture_related_entry_link import (
    ArchitectureRelatedEntryLink,
)
from modules.architecture.domain.value_objects.architecture_technology_link import (
    ArchitectureTechnologyLink,
)
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


class ArchitectureEntryFactory:
    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        title: str = "System Design",
        slug: str = "system-design",
        summary: str = "A short summary.",
        content: str = "Detailed architecture content.",
        publication_status: PublicationStatus = PublicationStatus.DRAFT,
        is_featured: bool = False,
        publish_at: datetime | None = None,
        seo_meta: SeoMeta | None = None,
        cover_media_id: UUID | None = None,
        technologies: list[ArchitectureTechnologyLink] | None = None,
        related_entries: list[ArchitectureRelatedEntryLink] | None = None,
        created_by: UUID | None = None,
        updated_by: UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        deleted_at: datetime | None = None,
    ) -> ArchitectureEntry:
        actor_id = created_by or uuid4()
        now = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return ArchitectureEntry(
            id=id or uuid7(),
            title=title,
            slug=slug,
            summary=summary,
            content=content,
            publication_status=publication_status,
            is_featured=is_featured,
            publish_at=publish_at,
            seo_meta=seo_meta or SeoMeta(),
            cover_media_id=cover_media_id,
            technologies=technologies or [],
            related_entries=related_entries or [],
            created_by=actor_id,
            updated_by=updated_by or actor_id,
            created_at=now,
            updated_at=updated_at or now,
            deleted_at=deleted_at,
        )

    @staticmethod
    def create_draft(**kwargs: object) -> ArchitectureEntry:
        return ArchitectureEntryFactory.create(**kwargs)  # type: ignore[arg-type]

    @staticmethod
    def create_published(
        *,
        publication_status: PublicationStatus = PublicationStatus.PUBLISHED,
        is_featured: bool = False,
        **kwargs: object,
    ) -> ArchitectureEntry:
        return ArchitectureEntryFactory.create(
            publication_status=publication_status,
            is_featured=is_featured,
            **kwargs,  # type: ignore[arg-type]
        )
