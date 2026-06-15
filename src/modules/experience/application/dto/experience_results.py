from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID


@dataclass(frozen=True)
class ExperienceTechnologyResult:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class ExperienceEntryResult:
    experience_id: UUID
    company: str
    company_url: str | None
    position: str
    description: str
    start_date: date
    end_date: date | None
    is_current: bool
    display_order: int
    logo_media_id: UUID | None
    technologies: list[ExperienceTechnologyResult]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ExperienceEntryListItemResult:
    experience_id: UUID
    company: str
    position: str
    start_date: date
    end_date: date | None
    is_current: bool
    display_order: int
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ExperienceEntryListResult:
    items: list[ExperienceEntryListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
