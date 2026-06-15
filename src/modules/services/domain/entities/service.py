from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modules.services.domain.exceptions.service_errors import InvalidServiceError


class Service:
    def __init__(
        self,
        *,
        id: UUID,
        title: str,
        slug: str,
        summary: str,
        description: str,
        icon_key: str,
        display_order: int,
        is_active: bool,
        created_by: UUID,
        updated_by: UUID,
        created_at: datetime,
        updated_at: datetime,
    ) -> None:
        self._id = id
        self._title = _normalize_required_text(title, "title")
        self._slug = _normalize_required_text(slug, "slug")
        self._summary = _normalize_required_text(summary, "summary")
        self._description = _normalize_required_text(description, "description")
        self._icon_key = _normalize_required_text(icon_key, "icon_key")
        self._display_order = _normalize_display_order(display_order)
        self._is_active = is_active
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
        summary: str,
        description: str,
        icon_key: str,
        display_order: int,
        is_active: bool,
        created_by: UUID,
        created_at: datetime,
    ) -> Service:
        return cls(
            id=id,
            title=title,
            slug=slug,
            summary=summary,
            description=description,
            icon_key=icon_key,
            display_order=display_order,
            is_active=is_active,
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
    def summary(self) -> str:
        return self._summary

    @property
    def description(self) -> str:
        return self._description

    @property
    def icon_key(self) -> str:
        return self._icon_key

    @property
    def display_order(self) -> int:
        return self._display_order

    @property
    def is_active(self) -> bool:
        return self._is_active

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
        summary: str,
        description: str,
        icon_key: str,
        display_order: int,
        is_active: bool,
        updated_by: UUID,
        updated_at: datetime,
    ) -> None:
        self._title = _normalize_required_text(title, "title")
        self._slug = _normalize_required_text(slug, "slug")
        self._summary = _normalize_required_text(summary, "summary")
        self._description = _normalize_required_text(description, "description")
        self._icon_key = _normalize_required_text(icon_key, "icon_key")
        self._display_order = _normalize_display_order(display_order)
        self._is_active = is_active
        self._updated_by = updated_by
        self._updated_at = updated_at


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidServiceError(f"{field_name} must not be empty.")
    return normalized


def _normalize_display_order(value: int) -> int:
    if value < 0:
        raise InvalidServiceError("display_order must be greater than or equal to 0.")
    return value
