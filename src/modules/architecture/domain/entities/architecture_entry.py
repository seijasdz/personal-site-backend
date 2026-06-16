from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modules.architecture.domain.exceptions.architecture_errors import (
    ArchitectureEntryAlreadyDeletedError,
    DuplicateArchitectureTechnologyError,
    DuplicateRelatedArchitectureEntryError,
    InvalidArchitectureEntryError,
    SelfRelatedArchitectureEntryError,
)
from modules.architecture.domain.value_objects.architecture_related_entry_link import (
    ArchitectureRelatedEntryLink,
)
from modules.architecture.domain.value_objects.architecture_technology_link import (
    ArchitectureTechnologyLink,
)
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


class ArchitectureEntry:
    def __init__(
        self,
        *,
        id: UUID,
        title: str,
        slug: str,
        summary: str,
        content: str,
        publication_status: PublicationStatus,
        is_featured: bool,
        publish_at: datetime | None,
        seo_meta: SeoMeta,
        cover_media_id: UUID | None,
        technologies: list[ArchitectureTechnologyLink],
        related_entries: list[ArchitectureRelatedEntryLink],
        created_by: UUID,
        updated_by: UUID,
        created_at: datetime,
        updated_at: datetime,
        deleted_at: datetime | None,
    ) -> None:
        self._id = id
        self._title = _normalize_required_text(title, "title")
        self._slug = _normalize_required_text(slug, "slug")
        self._summary = _normalize_required_text(summary, "summary")
        self._content = _normalize_required_text(content, "content")
        self._publication_status = publication_status
        self._is_featured = is_featured
        self._publish_at = publish_at
        self._seo_meta = seo_meta
        self._cover_media_id = cover_media_id
        self._technologies = _normalize_technologies(technologies)
        self._related_entries = _normalize_related_entries(id, related_entries)
        self._created_by = created_by
        self._updated_by = updated_by
        self._created_at = created_at
        self._updated_at = updated_at
        self._deleted_at = deleted_at
        _validate_featured_state(is_featured, publication_status)

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        title: str,
        slug: str,
        summary: str,
        content: str,
        created_by: UUID,
        created_at: datetime,
        seo_meta: SeoMeta | None = None,
        publish_at: datetime | None = None,
        cover_media_id: UUID | None = None,
        technologies: list[ArchitectureTechnologyLink] | None = None,
        related_entries: list[ArchitectureRelatedEntryLink] | None = None,
    ) -> ArchitectureEntry:
        if publish_at is not None:
            _validate_publish_at(publish_at, reference_time=created_at)

        return cls(
            id=id,
            title=title,
            slug=slug,
            summary=summary,
            content=content,
            publication_status=PublicationStatus.DRAFT,
            is_featured=False,
            publish_at=publish_at,
            seo_meta=seo_meta or SeoMeta(),
            cover_media_id=cover_media_id,
            technologies=technologies or [],
            related_entries=related_entries or [],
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
    def title(self) -> str:
        return self._title

    @property
    def slug(self) -> str:
        return self._slug

    @property
    def summary(self) -> str:
        return self._summary

    @property
    def content(self) -> str:
        return self._content

    @property
    def publication_status(self) -> PublicationStatus:
        return self._publication_status

    @property
    def is_featured(self) -> bool:
        return self._is_featured

    @property
    def publish_at(self) -> datetime | None:
        return self._publish_at

    @property
    def seo_meta(self) -> SeoMeta:
        return self._seo_meta

    @property
    def cover_media_id(self) -> UUID | None:
        return self._cover_media_id

    @property
    def technologies(self) -> list[ArchitectureTechnologyLink]:
        return list(self._technologies)

    @property
    def related_entries(self) -> list[ArchitectureRelatedEntryLink]:
        return list(self._related_entries)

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
        title: str,
        slug: str,
        summary: str,
        content: str,
        is_featured: bool,
        updated_by: UUID,
        updated_at: datetime,
        seo_meta: SeoMeta,
        publish_at: datetime | None = None,
        cover_media_id: UUID | None = None,
        technologies: list[ArchitectureTechnologyLink] | None = None,
        related_entries: list[ArchitectureRelatedEntryLink] | None = None,
    ) -> None:
        if self._deleted_at is not None:
            raise ArchitectureEntryAlreadyDeletedError(
                "Deleted architecture entries cannot be updated."
            )

        if publish_at is not None:
            _validate_publish_at(publish_at, reference_time=updated_at)

        next_status = self._publication_status
        if next_status == PublicationStatus.PUBLISHED:
            _validate_publishable_content(title=title, slug=slug, content=content)

        _validate_featured_state(is_featured, next_status)

        self._title = _normalize_required_text(title, "title")
        self._slug = _normalize_required_text(slug, "slug")
        self._summary = _normalize_required_text(summary, "summary")
        self._content = _normalize_required_text(content, "content")
        self._is_featured = is_featured
        self._publish_at = publish_at
        self._seo_meta = seo_meta
        self._cover_media_id = cover_media_id
        self._technologies = _normalize_technologies(technologies or [])
        self._related_entries = _normalize_related_entries(
            self._id,
            related_entries or [],
        )
        self._updated_by = updated_by
        self._updated_at = updated_at

    def publish(self, *, updated_by: UUID, updated_at: datetime) -> None:
        if self._deleted_at is not None:
            raise ArchitectureEntryAlreadyDeletedError(
                "Deleted architecture entries cannot be published."
            )

        if self._publication_status == PublicationStatus.PUBLISHED:
            raise InvalidArchitectureEntryError(
                "Architecture entry is already published."
            )

        _validate_publishable_content(
            title=self._title,
            slug=self._slug,
            content=self._content,
        )

        self._publication_status = PublicationStatus.PUBLISHED
        self._updated_by = updated_by
        self._updated_at = updated_at

    def archive(self, *, updated_by: UUID, updated_at: datetime) -> None:
        if self._deleted_at is not None:
            raise ArchitectureEntryAlreadyDeletedError(
                "Deleted architecture entries cannot be archived."
            )

        if self._publication_status != PublicationStatus.PUBLISHED:
            raise InvalidArchitectureEntryError(
                "Only published architecture entries can be archived."
            )

        self._publication_status = PublicationStatus.ARCHIVED
        self._updated_by = updated_by
        self._updated_at = updated_at

    def soft_delete(self, *, at: datetime, deleted_by: UUID) -> None:
        if self._deleted_at is not None:
            raise ArchitectureEntryAlreadyDeletedError(
                "Architecture entry is already deleted."
            )
        self._deleted_at = at
        self._updated_by = deleted_by
        self._updated_at = at


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidArchitectureEntryError(f"{field_name} must not be empty.")
    return normalized


def _normalize_technologies(
    technologies: list[ArchitectureTechnologyLink],
) -> list[ArchitectureTechnologyLink]:
    seen: set[UUID] = set()
    for link in technologies:
        if link.technology_id in seen:
            raise DuplicateArchitectureTechnologyError(
                "Duplicate technology assignments are not allowed."
            )
        seen.add(link.technology_id)
    return list(technologies)


def _normalize_related_entries(
    architecture_entry_id: UUID,
    related_entries: list[ArchitectureRelatedEntryLink],
) -> list[ArchitectureRelatedEntryLink]:
    seen: set[UUID] = set()
    for link in related_entries:
        if link.related_entry_id == architecture_entry_id:
            raise SelfRelatedArchitectureEntryError(
                "An architecture entry cannot reference itself as related."
            )
        if link.related_entry_id in seen:
            raise DuplicateRelatedArchitectureEntryError(
                "Duplicate related entry assignments are not allowed."
            )
        seen.add(link.related_entry_id)
    return list(related_entries)


def _validate_publishable_content(*, title: str, slug: str, content: str) -> None:
    for field_name, value in (
        ("title", title),
        ("slug", slug),
        ("content", content),
    ):
        if not value.strip():
            raise InvalidArchitectureEntryError(
                f"Published architecture entries must have a non-empty {field_name}."
            )


def _validate_featured_state(
    is_featured: bool,
    publication_status: PublicationStatus,
) -> None:
    if is_featured and publication_status != PublicationStatus.PUBLISHED:
        raise InvalidArchitectureEntryError(
            "Featured architecture entries must already be published."
        )


def _validate_publish_at(publish_at: datetime, *, reference_time: datetime) -> None:
    if publish_at <= reference_time:
        raise InvalidArchitectureEntryError("publish_at must be in the future.")
