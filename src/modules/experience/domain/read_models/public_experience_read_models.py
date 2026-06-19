from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID


@dataclass(frozen=True)
class PublicExperienceTechnologyReadModel:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicExperienceListItemReadModel:
    id: UUID
    company: str
    company_url: str | None
    position: str
    description: str
    start_date: date
    end_date: date | None
    is_current: bool
    display_order: int
    logo_media_id: UUID | None
    technologies: list[PublicExperienceTechnologyReadModel]
    created_at: datetime
    updated_at: datetime
