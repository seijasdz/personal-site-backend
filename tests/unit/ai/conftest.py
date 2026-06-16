from datetime import UTC, datetime
from uuid import UUID, uuid4

from core.uuid7 import uuid7
from modules.ai.domain.entities.ai_showcase_entry import AiShowcaseEntry
from modules.ai.domain.value_objects.ai_showcase_related_entry_link import (
    AiShowcaseRelatedEntryLink,
)
from modules.ai.domain.value_objects.ai_showcase_technology_link import (
    AiShowcaseTechnologyLink,
)
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


class AiShowcaseEntryFactory:
    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        title: str = "System Design",
        slug: str = "system-design",
        summary: str = "A short summary.",
        content: str = "Detailed AI showcase content.",
        publication_status: PublicationStatus = PublicationStatus.DRAFT,
        is_featured: bool = False,
        publish_at: datetime | None = None,
        seo_meta: SeoMeta | None = None,
        cover_media_id: UUID | None = None,
        technologies: list[AiShowcaseTechnologyLink] | None = None,
        related_entries: list[AiShowcaseRelatedEntryLink] | None = None,
        created_by: UUID | None = None,
        updated_by: UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        deleted_at: datetime | None = None,
    ) -> AiShowcaseEntry:
        actor_id = created_by or uuid4()
        now = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return AiShowcaseEntry(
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
    def create_draft(**kwargs: object) -> AiShowcaseEntry:
        return AiShowcaseEntryFactory.create(**kwargs)  # type: ignore[arg-type]

    @staticmethod
    def create_published(
        *,
        publication_status: PublicationStatus = PublicationStatus.PUBLISHED,
        is_featured: bool = False,
        **kwargs: object,
    ) -> AiShowcaseEntry:
        return AiShowcaseEntryFactory.create(
            publication_status=publication_status,
            is_featured=is_featured,
            **kwargs,  # type: ignore[arg-type]
        )
