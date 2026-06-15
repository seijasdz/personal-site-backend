from datetime import date
from uuid import UUID

from pydantic import BaseModel, Field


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
    technologies: list[CertificationTechnologyRequest] = Field(default_factory=list)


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
    technologies: list[CertificationTechnologyRequest] = Field(default_factory=list)
