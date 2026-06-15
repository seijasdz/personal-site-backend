from datetime import UTC, datetime
from uuid import UUID, uuid4

from core.uuid7 import uuid7
from modules.technologies.domain.entities.technology import Technology
from shared.domain.enums.technology_category import TechnologyCategory


class TechnologyFactory:
    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        name: str = "Python",
        slug: str = "python",
        description: str | None = "Python language",
        website: str | None = "https://python.org",
        category: TechnologyCategory = TechnologyCategory.LANGUAGE,
        icon_media_id: UUID | None = None,
        created_by: UUID | None = None,
        updated_by: UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        deleted_at: datetime | None = None,
    ) -> Technology:
        actor_id = created_by or uuid4()
        now = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return Technology(
            id=id or uuid7(),
            name=name,
            slug=slug,
            description=description,
            website=website,
            category=category,
            icon_media_id=icon_media_id,
            created_by=actor_id,
            updated_by=updated_by or actor_id,
            created_at=now,
            updated_at=updated_at or now,
            deleted_at=deleted_at,
        )
