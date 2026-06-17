from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from modules.media.domain.exceptions.media_errors import (
    InvalidMediaAssetError,
    MediaAssetAlreadyDeletedError,
)
from shared.domain.enums.publication_status import PublicationStatus


class MediaAsset:
    def __init__(
        self,
        *,
        id: UUID,
        storage_path: str,
        filename: str,
        mime_type: str,
        size: int,
        width: int | None,
        height: int | None,
        checksum: str,
        metadata: dict[str, Any],
        alt_text: str | None,
        publication_status: PublicationStatus,
        created_at: datetime,
        updated_at: datetime,
        deleted_at: datetime | None,
    ) -> None:
        self._id = id
        self._storage_path = _normalize_required_text(storage_path, "storage_path")
        self._filename = _normalize_required_text(filename, "filename")
        self._mime_type = _normalize_required_text(mime_type, "mime_type")
        self._size = _validate_non_negative(size, "size")
        self._width = _validate_optional_non_negative(width, "width")
        self._height = _validate_optional_non_negative(height, "height")
        self._checksum = _normalize_required_text(checksum, "checksum")
        self._metadata = dict(metadata)
        self._alt_text = alt_text.strip() if alt_text is not None else None
        self._publication_status = publication_status
        self._created_at = created_at
        self._updated_at = updated_at
        self._deleted_at = deleted_at

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        storage_path: str,
        filename: str,
        mime_type: str,
        size: int,
        width: int | None = None,
        height: int | None = None,
        checksum: str,
        metadata: dict[str, Any] | None = None,
        alt_text: str | None = None,
        created_at: datetime,
    ) -> MediaAsset:
        return cls(
            id=id,
            storage_path=storage_path,
            filename=filename,
            mime_type=mime_type,
            size=size,
            width=width,
            height=height,
            checksum=checksum,
            metadata=metadata or {},
            alt_text=alt_text,
            publication_status=PublicationStatus.DRAFT,
            created_at=created_at,
            updated_at=created_at,
            deleted_at=None,
        )

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def storage_path(self) -> str:
        return self._storage_path

    @property
    def filename(self) -> str:
        return self._filename

    @property
    def mime_type(self) -> str:
        return self._mime_type

    @property
    def size(self) -> int:
        return self._size

    @property
    def width(self) -> int | None:
        return self._width

    @property
    def height(self) -> int | None:
        return self._height

    @property
    def checksum(self) -> str:
        return self._checksum

    @property
    def metadata(self) -> dict[str, Any]:
        return dict(self._metadata)

    @property
    def alt_text(self) -> str | None:
        return self._alt_text

    @property
    def publication_status(self) -> PublicationStatus:
        return self._publication_status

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

    @property
    def is_publicly_available(self) -> bool:
        return (
            not self.is_deleted
            and self._publication_status == PublicationStatus.PUBLISHED
        )

    def publish(self, *, updated_at: datetime) -> None:
        if self._deleted_at is not None:
            raise MediaAssetAlreadyDeletedError(
                "Deleted media assets cannot be published."
            )

        if self._publication_status == PublicationStatus.PUBLISHED:
            raise InvalidMediaAssetError("Media asset is already published.")

        self._publication_status = PublicationStatus.PUBLISHED
        self._updated_at = updated_at

    def archive(self, *, updated_at: datetime) -> None:
        if self._deleted_at is not None:
            raise MediaAssetAlreadyDeletedError(
                "Deleted media assets cannot be archived."
            )

        if self._publication_status != PublicationStatus.PUBLISHED:
            raise InvalidMediaAssetError("Only published media assets can be archived.")

        self._publication_status = PublicationStatus.ARCHIVED
        self._updated_at = updated_at

    def soft_delete(self, *, at: datetime) -> None:
        if self._deleted_at is not None:
            raise MediaAssetAlreadyDeletedError("Media asset is already deleted.")
        self._deleted_at = at
        self._updated_at = at


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidMediaAssetError(f"{field_name} must not be empty.")
    return normalized


def _validate_non_negative(value: int, field_name: str) -> int:
    if value < 0:
        raise InvalidMediaAssetError(
            f"{field_name} must be greater than or equal to 0."
        )
    return value


def _validate_optional_non_negative(value: int | None, field_name: str) -> int | None:
    if value is None:
        return None
    return _validate_non_negative(value, field_name)
