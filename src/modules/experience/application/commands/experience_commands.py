from dataclasses import dataclass
from datetime import date
from uuid import UUID


@dataclass(frozen=True)
class ExperienceTechnologyCommand:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class CreateExperienceEntryCommand:
    company: str
    position: str
    description: str
    start_date: date
    is_current: bool
    display_order: int
    actor_id: UUID
    company_url: str | None = None
    end_date: date | None = None
    logo_media_id: UUID | None = None
    technologies: list[ExperienceTechnologyCommand] | None = None


@dataclass(frozen=True)
class UpdateExperienceEntryCommand:
    experience_id: UUID
    company: str
    position: str
    description: str
    start_date: date
    is_current: bool
    display_order: int
    actor_id: UUID
    company_url: str | None = None
    end_date: date | None = None
    logo_media_id: UUID | None = None
    technologies: list[ExperienceTechnologyCommand] | None = None


@dataclass(frozen=True)
class DeleteExperienceEntryCommand:
    experience_id: UUID
    actor_id: UUID
