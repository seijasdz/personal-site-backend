from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from shared.presentation.uuid_form import normalize_optional_uuid


class SeoMetaRequest(BaseModel):
    title: str = ""
    description: str = ""
    keywords: str = ""
    og_image: str = ""


class AiShowcaseTechnologyRequest(BaseModel):
    technology_id: UUID
    display_order: int = Field(ge=0)


class AiShowcaseRelatedEntryRequest(BaseModel):
    related_entry_id: UUID
    display_order: int = Field(ge=0)


class CreateAiShowcaseEntryRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    summary: str = Field(min_length=1)
    content: str = Field(min_length=1)
    slug: str | None = Field(default=None, max_length=255)
    seo_meta: SeoMetaRequest | None = None
    publish_at: datetime | None = None
    cover_media_id: UUID | None = None
    technologies: list[AiShowcaseTechnologyRequest] = Field(default_factory=list)
    related_entries: list[AiShowcaseRelatedEntryRequest] = Field(
        default_factory=list
    )

    @field_validator("cover_media_id", mode="before")
    @classmethod
    def normalize_cover_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)


class UpdateAiShowcaseEntryRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    summary: str = Field(min_length=1)
    content: str = Field(min_length=1)
    is_featured: bool
    slug: str | None = Field(default=None, max_length=255)
    seo_meta: SeoMetaRequest | None = None
    publish_at: datetime | None = None
    cover_media_id: UUID | None = None
    technologies: list[AiShowcaseTechnologyRequest] = Field(default_factory=list)
    related_entries: list[AiShowcaseRelatedEntryRequest] = Field(
        default_factory=list
    )

    @field_validator("cover_media_id", mode="before")
    @classmethod
    def normalize_cover_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)
