from datetime import UTC, datetime

import pytest
from tests.helpers.storage import read_storage_object
from tests.unit.media.application.fakes import (
    FakeMediaAssetRepository,
    FakeStoragePort,
    FakeUnitOfWork,
    fake_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.media.conftest import MediaAssetFactory

from core.uuid7 import uuid7
from modules.media.application.exceptions.media_application_errors import (
    MediaNotFoundError,
)
from modules.media.application.queries.get_media_query import GetMediaQuery
from modules.media.application.storage_path import build_media_storage_path
from modules.media.application.use_cases.get_public_media_use_case import (
    GetPublicMediaUseCase,
)
from shared.domain.enums.publication_status import PublicationStatus


@pytest.mark.asyncio
async def test_get_public_media_success_for_published_asset() -> None:
    media_id = uuid7()
    storage_path = build_media_storage_path(media_id, "photo.png")
    content = b"public-content"
    storage_port = FakeStoragePort()
    await storage_port.put_object(storage_path, content, "image/png")

    media_asset = MediaAssetFactory.build(
        id=media_id,
        storage_path=storage_path,
        filename="photo.png",
        mime_type="image/png",
        size=len(content),
        checksum="public-media-checksum",
        publication_status=PublicationStatus.PUBLISHED,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    repository = FakeMediaAssetRepository()
    repository.saved_assets[media_id] = media_asset

    use_case = GetPublicMediaUseCase(
        storage_port=storage_port,
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    result = await use_case.execute(GetMediaQuery(media_id=media_id))

    assert result.media_id == media_id
    assert await read_storage_object(result.storage_object) == content


@pytest.mark.asyncio
async def test_get_public_media_raises_not_found_for_draft_asset() -> None:
    media_id = uuid7()
    media_asset = MediaAssetFactory.create(
        id=media_id,
        checksum="draft-media-checksum",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    repository = FakeMediaAssetRepository()
    repository.saved_assets[media_id] = media_asset

    use_case = GetPublicMediaUseCase(
        storage_port=FakeStoragePort(),
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    with pytest.raises(MediaNotFoundError, match="Media asset not found"):
        await use_case.execute(GetMediaQuery(media_id=media_id))


@pytest.mark.asyncio
async def test_get_public_media_raises_not_found_for_archived_asset() -> None:
    media_id = uuid7()
    media_asset = MediaAssetFactory.build(
        id=media_id,
        checksum="archived-media-checksum",
        publication_status=PublicationStatus.ARCHIVED,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    repository = FakeMediaAssetRepository()
    repository.saved_assets[media_id] = media_asset

    use_case = GetPublicMediaUseCase(
        storage_port=FakeStoragePort(),
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    with pytest.raises(MediaNotFoundError, match="Media asset not found"):
        await use_case.execute(GetMediaQuery(media_id=media_id))
