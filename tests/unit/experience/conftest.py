from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from core.uuid7 import uuid7
from modules.experience.domain.entities.experience_entry import ExperienceEntry
from modules.experience.domain.value_objects.experience_technology_link import (
    ExperienceTechnologyLink,
)


class ExperienceEntryFactory:
    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        company: str = "Acme Corp",
        company_url: str | None = "https://acme.example",
        position: str = "Senior Engineer",
        description: str = "Built backend systems",
        start_date: date | None = None,
        end_date: date | None = None,
        is_current: bool = True,
        display_order: int = 0,
        logo_media_id: UUID | None = None,
        technologies: list[ExperienceTechnologyLink] | None = None,
        created_by: UUID | None = None,
        updated_by: UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> ExperienceEntry:
        actor_id = created_by or uuid4()
        now = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return ExperienceEntry(
            id=id or uuid7(),
            company=company,
            company_url=company_url,
            position=position,
            description=description,
            start_date=start_date or date(2024, 1, 1),
            end_date=end_date,
            is_current=is_current,
            display_order=display_order,
            logo_media_id=logo_media_id,
            technologies=technologies or [],
            created_by=actor_id,
            updated_by=updated_by or actor_id,
            created_at=now,
            updated_at=updated_at or now,
        )
