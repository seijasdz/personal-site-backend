from datetime import UTC, datetime, timedelta

import pytest
from tests.unit.media.conftest import MediaAssetFactory

from modules.media.domain.exceptions.media_errors import (
    InvalidMediaAssetError,
    MediaAssetAlreadyDeletedError,
)
from shared.domain.enums.publication_status import PublicationStatus


def test_create_media_asset_starts_as_draft_with_matching_timestamps() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)

    media_asset = MediaAssetFactory.create(created_at=created_at)

    assert media_asset.is_deleted is False
    assert media_asset.deleted_at is None
    assert media_asset.publication_status.value == "draft"
    assert media_asset.created_at == created_at
    assert media_asset.updated_at == created_at
    assert media_asset.metadata == {"source": "test"}


def test_create_media_asset_uses_uuidv7() -> None:
    media_asset = MediaAssetFactory.create()

    assert media_asset.id.version == 7


def test_soft_delete_sets_deleted_at_and_updates_timestamp() -> None:
    media_asset = MediaAssetFactory.create()
    deleted_at = media_asset.updated_at + timedelta(hours=1)

    media_asset.soft_delete(at=deleted_at)

    assert media_asset.is_deleted is True
    assert media_asset.deleted_at == deleted_at
    assert media_asset.updated_at == deleted_at


def test_soft_delete_rejects_already_deleted_media_asset() -> None:
    media_asset = MediaAssetFactory.create()
    media_asset.soft_delete(at=datetime(2026, 1, 2, tzinfo=UTC))

    with pytest.raises(MediaAssetAlreadyDeletedError, match="already deleted"):
        media_asset.soft_delete(at=datetime(2026, 1, 3, tzinfo=UTC))


def test_create_rejects_empty_storage_path() -> None:
    with pytest.raises(InvalidMediaAssetError, match="storage_path must not be empty"):
        MediaAssetFactory.build(storage_path="   ")


def test_create_rejects_empty_filename() -> None:
    with pytest.raises(InvalidMediaAssetError, match="filename must not be empty"):
        MediaAssetFactory.build(filename="")


def test_create_rejects_empty_mime_type() -> None:
    with pytest.raises(InvalidMediaAssetError, match="mime_type must not be empty"):
        MediaAssetFactory.build(mime_type="  ")


def test_create_rejects_empty_checksum() -> None:
    with pytest.raises(InvalidMediaAssetError, match="checksum must not be empty"):
        MediaAssetFactory.build(checksum="")


def test_create_rejects_negative_size() -> None:
    with pytest.raises(
        InvalidMediaAssetError,
        match="size must be greater than or equal to 0",
    ):
        MediaAssetFactory.build(size=-1)


def test_create_rejects_negative_width() -> None:
    with pytest.raises(
        InvalidMediaAssetError,
        match="width must be greater than or equal to 0",
    ):
        MediaAssetFactory.build(width=-10)


def test_create_rejects_negative_height() -> None:
    with pytest.raises(
        InvalidMediaAssetError,
        match="height must be greater than or equal to 0",
    ):
        MediaAssetFactory.build(height=-10)


def test_create_accepts_null_dimensions() -> None:
    media_asset = MediaAssetFactory.create(width=None, height=None)

    assert media_asset.width is None
    assert media_asset.height is None


def test_publish_transitions_draft_to_published() -> None:
    media_asset = MediaAssetFactory.create()
    published_at = datetime(2026, 1, 2, tzinfo=UTC)

    media_asset.publish(updated_at=published_at)

    assert media_asset.publication_status == PublicationStatus.PUBLISHED
    assert media_asset.updated_at == published_at


def test_publish_rejects_already_published_media_asset() -> None:
    media_asset = MediaAssetFactory.build(
        publication_status=PublicationStatus.PUBLISHED,
    )

    with pytest.raises(InvalidMediaAssetError, match="already published"):
        media_asset.publish(updated_at=datetime(2026, 1, 2, tzinfo=UTC))


def test_publish_rejects_deleted_media_asset() -> None:
    media_asset = MediaAssetFactory.create()
    media_asset.soft_delete(at=datetime(2026, 1, 2, tzinfo=UTC))

    with pytest.raises(MediaAssetAlreadyDeletedError, match="cannot be published"):
        media_asset.publish(updated_at=datetime(2026, 1, 3, tzinfo=UTC))


def test_archive_transitions_published_to_archived() -> None:
    media_asset = MediaAssetFactory.build(
        publication_status=PublicationStatus.PUBLISHED,
    )
    archived_at = datetime(2026, 1, 2, tzinfo=UTC)

    media_asset.archive(updated_at=archived_at)

    assert media_asset.publication_status == PublicationStatus.ARCHIVED
    assert media_asset.updated_at == archived_at


def test_archive_rejects_non_published_media_asset() -> None:
    media_asset = MediaAssetFactory.create()

    with pytest.raises(InvalidMediaAssetError, match="Only published"):
        media_asset.archive(updated_at=datetime(2026, 1, 2, tzinfo=UTC))


def test_is_publicly_available_requires_published_and_not_deleted() -> None:
    media_asset = MediaAssetFactory.build(
        publication_status=PublicationStatus.PUBLISHED,
    )

    assert media_asset.is_publicly_available is True

    draft_media = MediaAssetFactory.create()
    assert draft_media.is_publicly_available is False
