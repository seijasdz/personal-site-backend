from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel


class CertificationTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class CertificationResponse(BaseModel):
    certification_id: UUID
    title: str
    slug: str
    issuer: str
    issued_at: date
    expires_at: date | None
    credential_id: str | None
    credential_url: str | None
    is_featured: bool
    badge_media_id: UUID | None
    badge_key: str | None
    badge_image_url: str | None
    technologies: list[CertificationTechnologyResponse]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


class CertificationListItemResponse(BaseModel):
    certification_id: UUID
    title: str
    slug: str
    issuer: str
    issued_at: date
    expires_at: date | None
    is_featured: bool
    badge_key: str | None
    badge_image_url: str | None
    created_at: datetime
    updated_at: datetime


class CertificationListResponse(BaseModel):
    items: list[CertificationListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
