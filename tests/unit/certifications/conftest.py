from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from core.uuid7 import uuid7
from modules.certifications.domain.entities.certification import Certification
from modules.certifications.domain.value_objects.certification_technology_link import (
    CertificationTechnologyLink,
)


class CertificationFactory:
    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        title: str = "AWS Solutions Architect",
        slug: str = "aws-solutions-architect",
        issuer: str = "Amazon Web Services",
        issued_at: date | None = None,
        expires_at: date | None = None,
        credential_id: str | None = "ABC123",
        credential_url: str | None = "https://aws.amazon.com/cert",
        is_featured: bool = True,
        badge_media_id: UUID | None = None,
        badge_key: str | None = None,
        badge_image_url: str | None = None,
        technologies: list[CertificationTechnologyLink] | None = None,
        created_by: UUID | None = None,
        updated_by: UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> Certification:
        actor_id = created_by or uuid4()
        now = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return Certification(
            id=id or uuid7(),
            title=title,
            slug=slug,
            issuer=issuer,
            issued_at=issued_at or date(2024, 6, 1),
            expires_at=expires_at,
            credential_id=credential_id,
            credential_url=credential_url,
            is_featured=is_featured,
            badge_media_id=badge_media_id,
            badge_key=badge_key,
            badge_image_url=badge_image_url,
            technologies=technologies or [],
            created_by=actor_id,
            updated_by=updated_by or actor_id,
            created_at=now,
            updated_at=updated_at or now,
        )
