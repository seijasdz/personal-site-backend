from datetime import UTC, datetime
from uuid import UUID, uuid4

from core.uuid7 import uuid7
from modules.services.domain.entities.service import Service


class ServiceFactory:
    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        title: str = "Backend Development",
        slug: str = "backend",
        summary: str = "Backend services summary",
        description: str = "Backend services description",
        icon_key: str = "backend",
        display_order: int = 0,
        is_active: bool = True,
        created_by: UUID | None = None,
        updated_by: UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> Service:
        actor_id = created_by or uuid4()
        now = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return Service(
            id=id or uuid7(),
            title=title,
            slug=slug,
            summary=summary,
            description=description,
            icon_key=icon_key,
            display_order=display_order,
            is_active=is_active,
            created_by=actor_id,
            updated_by=updated_by or actor_id,
            created_at=now,
            updated_at=updated_at or now,
        )
