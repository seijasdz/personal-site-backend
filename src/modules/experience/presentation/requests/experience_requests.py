from datetime import date
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from shared.presentation.uuid_form import normalize_optional_uuid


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

    @field_validator("logo_media_id", mode="before")
    @classmethod
    def normalize_logo_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)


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

    @field_validator("logo_media_id", mode="before")
    @classmethod
    def normalize_logo_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)
