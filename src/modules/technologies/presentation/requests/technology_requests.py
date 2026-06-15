from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from shared.domain.enums.technology_category import TechnologyCategory
from shared.presentation.uuid_form import normalize_optional_uuid


class CreateTechnologyRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    category: TechnologyCategory
    slug: str | None = Field(default=None, max_length=255)
    description: str | None = None
    website: str | None = None
    icon_media_id: UUID | None = None

    @field_validator("icon_media_id", mode="before")
    @classmethod
    def normalize_icon_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)


class UpdateTechnologyRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    category: TechnologyCategory
    slug: str | None = Field(default=None, max_length=255)
    description: str | None = None
    website: str | None = None
    icon_media_id: UUID | None = None

    @field_validator("icon_media_id", mode="before")
    @classmethod
    def normalize_icon_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)
