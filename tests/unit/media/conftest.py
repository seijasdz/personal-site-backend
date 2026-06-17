from datetime import UTC, datetime
from uuid import UUID

from core.uuid7 import uuid7
from modules.media.domain.entities.media_asset import MediaAsset
from shared.domain.enums.publication_status import PublicationStatus


def utc_now() -> datetime:
    return datetime.now(UTC)


class MediaAssetFactory:
    @staticmethod
    def build(
        *,
        id: UUID | None = None,
        storage_path: str = "media/example.png",
        filename: str = "example.png",
        mime_type: str = "image/png",
        size: int = 1024,
        width: int | None = 800,
        height: int | None = 600,
        checksum: str = "abc123checksum",
        metadata: dict[str, object] | None = None,
        alt_text: str | None = "Example image",
        publication_status: PublicationStatus = PublicationStatus.DRAFT,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        deleted_at: datetime | None = None,
    ) -> MediaAsset:
        timestamp = created_at or utc_now()
        return MediaAsset(
            id=id or uuid7(),
            storage_path=storage_path,
            filename=filename,
            mime_type=mime_type,
            size=size,
            width=width,
            height=height,
            checksum=checksum,
            metadata=metadata or {"source": "test"},
            alt_text=alt_text,
            publication_status=publication_status,
            created_at=timestamp,
            updated_at=updated_at or timestamp,
            deleted_at=deleted_at,
        )

    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        storage_path: str = "media/example.png",
        filename: str = "example.png",
        mime_type: str = "image/png",
        size: int = 1024,
        width: int | None = 800,
        height: int | None = 600,
        checksum: str = "abc123checksum",
        metadata: dict[str, object] | None = None,
        alt_text: str | None = "Example image",
        publication_status: PublicationStatus = PublicationStatus.DRAFT,
        created_at: datetime | None = None,
    ) -> MediaAsset:
        return MediaAsset.create(
            id=id or uuid7(),
            storage_path=storage_path,
            filename=filename,
            mime_type=mime_type,
            size=size,
            width=width,
            height=height,
            checksum=checksum,
            metadata=metadata or {"source": "test"},
            alt_text=alt_text,
            created_at=created_at or utc_now(),
        )
