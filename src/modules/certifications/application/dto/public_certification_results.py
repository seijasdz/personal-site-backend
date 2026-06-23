from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID


@dataclass(frozen=True)
class PublicCertificationTechnologyResult:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicCertificationListItemResult:
    id: UUID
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
    technologies: list[PublicCertificationTechnologyResult]
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicCertificationListResult:
    items: list[PublicCertificationListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
