from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modules.blog.domain.exceptions.blog_errors import InvalidBlogCategoryError


class BlogCategory:
    def __init__(
        self,
        *,
        id: UUID,
        name: str,
        slug: str,
        description: str | None,
        created_by: UUID,
        updated_by: UUID,
        created_at: datetime,
        updated_at: datetime,
    ) -> None:
        self._id = id
        self._name = _normalize_required_text(name, "name")
        self._slug = _normalize_required_text(slug, "slug")
        self._description = _normalize_optional_text(description)
        self._created_by = created_by
        self._updated_by = updated_by
        self._created_at = created_at
        self._updated_at = updated_at

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        name: str,
        slug: str,
        created_by: UUID,
        created_at: datetime,
        description: str | None = None,
    ) -> BlogCategory:
        return cls(
            id=id,
            name=name,
            slug=slug,
            description=description,
            created_by=created_by,
            updated_by=created_by,
            created_at=created_at,
            updated_at=created_at,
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
        name: str,
        slug: str,
        updated_by: UUID,
        updated_at: datetime,
        description: str | None = None,
    ) -> None:
        self._name = _normalize_required_text(name, "name")
        self._slug = _normalize_required_text(slug, "slug")
        self._description = _normalize_optional_text(description)
        self._updated_by = updated_by
        self._updated_at = updated_at


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidBlogCategoryError(f"{field_name} must not be empty.")
    return normalized


def _normalize_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    return normalized or None
