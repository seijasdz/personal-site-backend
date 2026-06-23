from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID


@dataclass(frozen=True)
class PublicCertificationTechnologyReadModel:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicCertificationListItemReadModel:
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
    technologies: list[PublicCertificationTechnologyReadModel]
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicCertificationListFilters:
    featured: bool | None = None
