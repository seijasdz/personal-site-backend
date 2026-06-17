from datetime import UTC, datetime

import pytest
from tests.unit.media.application.fakes import (
    FakeMediaAssetRepository,
    FakeUnitOfWork,
    fake_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.media.conftest import MediaAssetFactory

from core.uuid7 import uuid7
from modules.media.application.commands.media_lifecycle_commands import (
    ArchiveMediaCommand,
    PublishMediaCommand,
)
from modules.media.application.exceptions.media_application_errors import (
    InvalidMediaOperationError,
    MediaNotFoundError,
)
from modules.media.application.use_cases.media_lifecycle_use_cases import (
    ArchiveMediaUseCase,
    PublishMediaUseCase,
)
from shared.domain.enums.publication_status import PublicationStatus


class FixedClock:
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


@pytest.mark.asyncio
async def test_publish_media_transitions_draft_to_published() -> None:
    media_id = uuid7()
    media_asset = MediaAssetFactory.create(
        id=media_id,
        checksum="publish-media-checksum",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    repository = FakeMediaAssetRepository()
    repository.saved_assets[media_id] = media_asset
    clock = FixedClock(datetime(2026, 1, 2, tzinfo=UTC))

    use_case = PublishMediaUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        clock=clock,
    )

    result = await use_case.execute(PublishMediaCommand(media_id=media_id))

    assert result.publication_status == PublicationStatus.PUBLISHED
    assert result.updated_at == clock.now()
    assert repository.saved_assets[media_id].publication_status == (
        PublicationStatus.PUBLISHED
    )


@pytest.mark.asyncio
async def test_publish_media_raises_not_found_for_missing_asset() -> None:
    use_case = PublishMediaUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeMediaAssetRepository()),
    )

    with pytest.raises(MediaNotFoundError, match="Media asset not found"):
        await use_case.execute(PublishMediaCommand(media_id=uuid7()))


@pytest.mark.asyncio
async def test_publish_media_raises_invalid_operation_for_already_published() -> None:
    media_id = uuid7()
    media_asset = MediaAssetFactory.build(
        id=media_id,
        checksum="already-published-checksum",
        publication_status=PublicationStatus.PUBLISHED,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    repository = FakeMediaAssetRepository()
    repository.saved_assets[media_id] = media_asset

    use_case = PublishMediaUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    with pytest.raises(InvalidMediaOperationError, match="already published"):
        await use_case.execute(PublishMediaCommand(media_id=media_id))


@pytest.mark.asyncio
async def test_archive_media_transitions_published_to_archived() -> None:
    media_id = uuid7()
    media_asset = MediaAssetFactory.build(
        id=media_id,
        checksum="archive-media-checksum",
        publication_status=PublicationStatus.PUBLISHED,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    repository = FakeMediaAssetRepository()
    repository.saved_assets[media_id] = media_asset
    clock = FixedClock(datetime(2026, 1, 3, tzinfo=UTC))

    use_case = ArchiveMediaUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        clock=clock,
    )

    result = await use_case.execute(ArchiveMediaCommand(media_id=media_id))

    assert result.publication_status == PublicationStatus.ARCHIVED
    assert result.updated_at == clock.now()


@pytest.mark.asyncio
async def test_archive_media_raises_invalid_operation_for_draft_asset() -> None:
    media_id = uuid7()
    media_asset = MediaAssetFactory.create(
        id=media_id,
        checksum="draft-archive-checksum",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    repository = FakeMediaAssetRepository()
    repository.saved_assets[media_id] = media_asset

    use_case = ArchiveMediaUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    with pytest.raises(InvalidMediaOperationError, match="Only published"):
        await use_case.execute(ArchiveMediaCommand(media_id=media_id))
