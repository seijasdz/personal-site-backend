from datetime import date
from uuid import UUID

from pydantic import BaseModel, Field


class ExperienceTechnologyRequest(BaseModel):
    technology_id: UUID
    display_order: int = Field(ge=0)


class CreateExperienceRequest(BaseModel):
    company: str = Field(min_length=1, max_length=255)
    position: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    start_date: date
    is_current: bool
    display_order: int = Field(ge=0)
    company_url: str | None = None
    end_date: date | None = None
    logo_media_id: UUID | None = None
    technologies: list[ExperienceTechnologyRequest] = Field(default_factory=list)


class UpdateExperienceRequest(BaseModel):
    company: str = Field(min_length=1, max_length=255)
    position: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    start_date: date
    is_current: bool
    display_order: int = Field(ge=0)
    company_url: str | None = None
    end_date: date | None = None
    logo_media_id: UUID | None = None
    technologies: list[ExperienceTechnologyRequest] = Field(default_factory=list)
