from dataclasses import dataclass
from datetime import date
from uuid import UUID


@dataclass(frozen=True)
class CertificationTechnologyCommand:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class CreateCertificationCommand:
    title: str
    issuer: str
    issued_at: date
    is_featured: bool
    actor_id: UUID
    slug: str | None = None
    expires_at: date | None = None
    credential_id: str | None = None
    credential_url: str | None = None
    badge_media_id: UUID | None = None
    badge_key: str | None = None
    badge_image_url: str | None = None
    technologies: list[CertificationTechnologyCommand] | None = None


@dataclass(frozen=True)
class UpdateCertificationCommand:
    certification_id: UUID
    title: str
    issuer: str
    issued_at: date
    is_featured: bool
    actor_id: UUID
    slug: str | None = None
    expires_at: date | None = None
    credential_id: str | None = None
    credential_url: str | None = None
    badge_media_id: UUID | None = None
    badge_key: str | None = None
    badge_image_url: str | None = None
    technologies: list[CertificationTechnologyCommand] | None = None


@dataclass(frozen=True)
class DeleteCertificationCommand:
    certification_id: UUID
    actor_id: UUID
