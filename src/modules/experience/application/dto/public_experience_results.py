from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID


@dataclass(frozen=True)
class PublicExperienceTechnologyResult:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicExperienceListItemResult:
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
    technologies: list[PublicExperienceTechnologyResult]
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicExperienceListResult:
    items: list[PublicExperienceListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
