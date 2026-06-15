from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from modules.experience.domain.exceptions.experience_errors import (
    DuplicateExperienceTechnologyError,
    InvalidExperienceError,
)
from modules.experience.domain.value_objects.experience_technology_link import (
    ExperienceTechnologyLink,
)


class ExperienceEntry:
    def __init__(
        self,
        *,
        id: UUID,
        company: str,
        company_url: str | None,
        position: str,
        description: str,
        start_date: date,
        end_date: date | None,
        is_current: bool,
        display_order: int,
        logo_media_id: UUID | None,
        technologies: list[ExperienceTechnologyLink],
        created_by: UUID,
        updated_by: UUID,
        created_at: datetime,
        updated_at: datetime,
    ) -> None:
        self._id = id
        self._company = _normalize_required_text(company, "company")
        self._company_url = _normalize_optional_text(company_url)
        self._position = _normalize_required_text(position, "position")
        self._description = _normalize_required_text(description, "description")
        self._start_date = start_date
        self._end_date = end_date
        self._is_current = is_current
        self._display_order = _normalize_display_order(display_order)
        self._logo_media_id = logo_media_id
        self._technologies = _normalize_technologies(technologies)
        self._created_by = created_by
        self._updated_by = updated_by
        self._created_at = created_at
        self._updated_at = updated_at
        _validate_current_position_invariant(
            is_current=self._is_current,
            end_date=self._end_date,
        )

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        company: str,
        position: str,
        description: str,
        start_date: date,
        is_current: bool,
        display_order: int,
        created_by: UUID,
        created_at: datetime,
        company_url: str | None = None,
        end_date: date | None = None,
        logo_media_id: UUID | None = None,
        technologies: list[ExperienceTechnologyLink] | None = None,
    ) -> ExperienceEntry:
        return cls(
            id=id,
            company=company,
            company_url=company_url,
            position=position,
            description=description,
            start_date=start_date,
            end_date=end_date,
            is_current=is_current,
            display_order=display_order,
            logo_media_id=logo_media_id,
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
    def company(self) -> str:
        return self._company

    @property
    def company_url(self) -> str | None:
        return self._company_url

    @property
    def position(self) -> str:
        return self._position

    @property
    def description(self) -> str:
        return self._description

    @property
    def start_date(self) -> date:
        return self._start_date

    @property
    def end_date(self) -> date | None:
        return self._end_date

    @property
    def is_current(self) -> bool:
        return self._is_current

    @property
    def display_order(self) -> int:
        return self._display_order

    @property
    def logo_media_id(self) -> UUID | None:
        return self._logo_media_id

    @property
    def technologies(self) -> list[ExperienceTechnologyLink]:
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
        company: str,
        position: str,
        description: str,
        start_date: date,
        is_current: bool,
        display_order: int,
        updated_by: UUID,
        updated_at: datetime,
        company_url: str | None = None,
        end_date: date | None = None,
        logo_media_id: UUID | None = None,
        technologies: list[ExperienceTechnologyLink] | None = None,
    ) -> None:
        self._company = _normalize_required_text(company, "company")
        self._company_url = _normalize_optional_text(company_url)
        self._position = _normalize_required_text(position, "position")
        self._description = _normalize_required_text(description, "description")
        self._start_date = start_date
        self._end_date = end_date
        self._is_current = is_current
        self._display_order = _normalize_display_order(display_order)
        self._logo_media_id = logo_media_id
        self._technologies = _normalize_technologies(technologies or [])
        self._updated_by = updated_by
        self._updated_at = updated_at
        _validate_current_position_invariant(
            is_current=self._is_current,
            end_date=self._end_date,
        )


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidExperienceError(f"{field_name} must not be empty.")
    return normalized


def _normalize_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    return normalized or None


def _normalize_display_order(value: int) -> int:
    if value < 0:
        raise InvalidExperienceError(
            "display_order must be greater than or equal to 0."
        )
    return value


def _normalize_technologies(
    technologies: list[ExperienceTechnologyLink],
) -> list[ExperienceTechnologyLink]:
    seen: set[UUID] = set()
    for link in technologies:
        if link.technology_id in seen:
            raise DuplicateExperienceTechnologyError(
                "Duplicate technology assignments are not allowed."
            )
        seen.add(link.technology_id)
    return list(technologies)


def _validate_current_position_invariant(
    *,
    is_current: bool,
    end_date: date | None,
) -> None:
    if is_current and end_date is not None:
        raise InvalidExperienceError(
            "Current experience entries must not have an end_date."
        )
