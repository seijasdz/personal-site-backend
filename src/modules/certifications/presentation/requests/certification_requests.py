from datetime import date
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from shared.presentation.uuid_form import normalize_optional_uuid


class CertificationTechnologyRequest(BaseModel):
    technology_id: UUID
    display_order: int = Field(ge=0)


class CreateCertificationRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    issuer: str = Field(min_length=1, max_length=255)
    issued_at: date
    is_featured: bool
    slug: str | None = Field(default=None, max_length=255)
    expires_at: date | None = None
    credential_id: str | None = Field(default=None, max_length=255)
    credential_url: str | None = None
    badge_media_id: UUID | None = None
    badge_key: str | None = Field(default=None, max_length=255)
    badge_image_url: str | None = None
    technologies: list[CertificationTechnologyRequest] = Field(default_factory=list)

    @field_validator("badge_media_id", mode="before")
    @classmethod
    def normalize_badge_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)


class UpdateCertificationRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    issuer: str = Field(min_length=1, max_length=255)
    issued_at: date
    is_featured: bool
    slug: str | None = Field(default=None, max_length=255)
    expires_at: date | None = None
    credential_id: str | None = Field(default=None, max_length=255)
    credential_url: str | None = None
    badge_media_id: UUID | None = None
    badge_key: str | None = Field(default=None, max_length=255)
    badge_image_url: str | None = None
    technologies: list[CertificationTechnologyRequest] = Field(default_factory=list)

    @field_validator("badge_media_id", mode="before")
    @classmethod
    def normalize_badge_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)
