from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modules.technologies.domain.exceptions.technology_errors import (
    InvalidTechnologyError,
    TechnologyAlreadyDeletedError,
)
from shared.domain.enums.technology_category import TechnologyCategory


class Technology:
    def __init__(
        self,
        *,
        id: UUID,
        name: str,
        slug: str,
        description: str | None,
        website: str | None,
        category: TechnologyCategory,
        icon_media_id: UUID | None,
        created_by: UUID,
        updated_by: UUID,
        created_at: datetime,
        updated_at: datetime,
        deleted_at: datetime | None,
    ) -> None:
        self._id = id
        self._name = _normalize_required_text(name, "name")
        self._slug = _normalize_required_text(slug, "slug")
        self._description = _normalize_optional_text(description)
        self._website = _normalize_optional_text(website)
        self._category = category
        self._icon_media_id = icon_media_id
        self._created_by = created_by
        self._updated_by = updated_by
        self._created_at = created_at
        self._updated_at = updated_at
        self._deleted_at = deleted_at

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        name: str,
        slug: str,
        category: TechnologyCategory,
        created_by: UUID,
        created_at: datetime,
        description: str | None = None,
        website: str | None = None,
        icon_media_id: UUID | None = None,
    ) -> Technology:
        return cls(
            id=id,
            name=name,
            slug=slug,
            description=description,
            website=website,
            category=category,
            icon_media_id=icon_media_id,
            created_by=created_by,
            updated_by=created_by,
            created_at=created_at,
            updated_at=created_at,
            deleted_at=None,
        )

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def slug(self) -> str:
        return self._slug

    @property
    def description(self) -> str | None:
        return self._description

    @property
    def website(self) -> str | None:
        return self._website

    @property
    def category(self) -> TechnologyCategory:
        return self._category

    @property
    def icon_media_id(self) -> UUID | None:
        return self._icon_media_id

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

    @property
    def deleted_at(self) -> datetime | None:
        return self._deleted_at

    @property
    def is_deleted(self) -> bool:
        return self._deleted_at is not None

    def update(
        self,
        *,
        name: str,
        slug: str,
        category: TechnologyCategory,
        updated_by: UUID,
        updated_at: datetime,
        description: str | None = None,
        website: str | None = None,
        icon_media_id: UUID | None = None,
    ) -> None:
        if self._deleted_at is not None:
            raise TechnologyAlreadyDeletedError(
                "Deleted technologies cannot be updated."
            )

        self._name = _normalize_required_text(name, "name")
        self._slug = _normalize_required_text(slug, "slug")
        self._description = _normalize_optional_text(description)
        self._website = _normalize_optional_text(website)
        self._category = category
        self._icon_media_id = icon_media_id
        self._updated_by = updated_by
        self._updated_at = updated_at

    def soft_delete(self, *, at: datetime, deleted_by: UUID) -> None:
        if self._deleted_at is not None:
            raise TechnologyAlreadyDeletedError("Technology is already deleted.")
        self._deleted_at = at
        self._updated_by = deleted_by
        self._updated_at = at


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidTechnologyError(f"{field_name} must not be empty.")
    return normalized


def _normalize_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    return normalized or None
