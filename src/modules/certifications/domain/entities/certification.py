from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from modules.certifications.domain.exceptions.certification_errors import (
    DuplicateCertificationTechnologyError,
    InvalidCertificationError,
)
from modules.certifications.domain.value_objects.certification_technology_link import (
    CertificationTechnologyLink,
)


class Certification:
    def __init__(
        self,
        *,
        id: UUID,
        title: str,
        slug: str,
        issuer: str,
        issued_at: date,
        expires_at: date | None,
        credential_id: str | None,
        credential_url: str | None,
        is_featured: bool,
        badge_media_id: UUID | None,
        badge_key: str | None,
        badge_image_url: str | None,
        technologies: list[CertificationTechnologyLink],
        created_by: UUID,
        updated_by: UUID,
        created_at: datetime,
        updated_at: datetime,
    ) -> None:
        self._id = id
        self._title = _normalize_required_text(title, "title")
        self._slug = _normalize_required_text(slug, "slug")
        self._issuer = _normalize_required_text(issuer, "issuer")
        self._issued_at = issued_at
        self._expires_at = expires_at
        self._credential_id = _normalize_optional_text(credential_id)
        self._credential_url = _normalize_optional_text(credential_url)
        self._is_featured = is_featured
        self._badge_media_id = badge_media_id
        self._badge_key = _normalize_optional_text(badge_key)
        self._badge_image_url = _normalize_optional_text(badge_image_url)
        self._technologies = _normalize_technologies(technologies)
        self._created_by = created_by
        self._updated_by = updated_by
        self._created_at = created_at
        self._updated_at = updated_at

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        title: str,
        slug: str,
        issuer: str,
        issued_at: date,
        is_featured: bool,
        created_by: UUID,
        created_at: datetime,
        expires_at: date | None = None,
        credential_id: str | None = None,
        credential_url: str | None = None,
        badge_media_id: UUID | None = None,
        badge_key: str | None = None,
        badge_image_url: str | None = None,
        technologies: list[CertificationTechnologyLink] | None = None,
    ) -> Certification:
        return cls(
            id=id,
            title=title,
            slug=slug,
            issuer=issuer,
            issued_at=issued_at,
            expires_at=expires_at,
            credential_id=credential_id,
            credential_url=credential_url,
            is_featured=is_featured,
            badge_media_id=badge_media_id,
            badge_key=badge_key,
            badge_image_url=badge_image_url,
            technologies=technologies or [],
            created_by=created_by,
            updated_by=created_by,
            created_at=created_at,
            updated_at=created_at,
        )

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def title(self) -> str:
        return self._title

    @property
    def slug(self) -> str:
        return self._slug

    @property
    def issuer(self) -> str:
        return self._issuer

    @property
    def issued_at(self) -> date:
        return self._issued_at

    @property
    def expires_at(self) -> date | None:
        return self._expires_at

    @property
    def credential_id(self) -> str | None:
        return self._credential_id

    @property
    def credential_url(self) -> str | None:
        return self._credential_url

    @property
    def is_featured(self) -> bool:
        return self._is_featured

    @property
    def badge_media_id(self) -> UUID | None:
        return self._badge_media_id

    @property
    def badge_key(self) -> str | None:
        return self._badge_key

    @property
    def badge_image_url(self) -> str | None:
        return self._badge_image_url

    @property
    def technologies(self) -> list[CertificationTechnologyLink]:
        return list(self._technologies)

    @property
    def created_by(self) -> UUID:
        return self._created_by

    @property
    def updated_by(self) -> UUID:
        return self._updated_by

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    def update(
        self,
        *,
        title: str,
        slug: str,
        issuer: str,
        issued_at: date,
        is_featured: bool,
        updated_by: UUID,
        updated_at: datetime,
        expires_at: date | None = None,
        credential_id: str | None = None,
        credential_url: str | None = None,
        badge_media_id: UUID | None = None,
        badge_key: str | None = None,
        badge_image_url: str | None = None,
        technologies: list[CertificationTechnologyLink] | None = None,
    ) -> None:
        self._title = _normalize_required_text(title, "title")
        self._slug = _normalize_required_text(slug, "slug")
        self._issuer = _normalize_required_text(issuer, "issuer")
        self._issued_at = issued_at
        self._expires_at = expires_at
        self._credential_id = _normalize_optional_text(credential_id)
        self._credential_url = _normalize_optional_text(credential_url)
        self._is_featured = is_featured
        self._badge_media_id = badge_media_id
        self._badge_key = _normalize_optional_text(badge_key)
        self._badge_image_url = _normalize_optional_text(badge_image_url)
        self._technologies = _normalize_technologies(technologies or [])
        self._updated_by = updated_by
        self._updated_at = updated_at


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidCertificationError(f"{field_name} must not be empty.")
    return normalized


def _normalize_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    return normalized or None


def _normalize_technologies(
    technologies: list[CertificationTechnologyLink],
) -> list[CertificationTechnologyLink]:
    seen: set[UUID] = set()
    for link in technologies:
        if link.technology_id in seen:
            raise DuplicateCertificationTechnologyError(
                "Duplicate technology assignments are not allowed."
            )
        seen.add(link.technology_id)
    return list(technologies)
