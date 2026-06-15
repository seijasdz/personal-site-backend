from datetime import UTC, datetime

import pytest
from tests.unit.media.application.fakes import (
    FakeEventDispatcher,
    FakeMediaAssetRepository,
    FakeStoragePort,
    FakeUnitOfWork,
    fake_repository_factory,
    fake_unit_of_work_factory,
)

from core.storage.exceptions import StorageOperationError
from modules.media.application.checksum import compute_media_checksum
from modules.media.application.commands.upload_media_command import UploadMediaCommand
from modules.media.application.exceptions.media_application_errors import (
    DuplicateMediaError,
    MediaUploadError,
)
from modules.media.application.use_cases.upload_media_use_case import UploadMediaUseCase
from modules.media.domain.events.media_uploaded_event import MediaUploadedEvent


class FixedClock:
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(datetime(2026, 1, 1, tzinfo=UTC))


@pytest.fixture
def upload_command() -> UploadMediaCommand:
    return UploadMediaCommand(
        content=b"upload-content",
        filename="photo.png",
        mime_type="image/png",
        width=100,
        height=50,
        alt_text="Photo",
        metadata={"source": "unit-test"},
    )


def build_upload_use_case(
    *,
    storage_port: FakeStoragePort,
    repository: FakeMediaAssetRepository,
    unit_of_work: FakeUnitOfWork,
    dispatcher: FakeEventDispatcher,
    clock: FixedClock,
) -> UploadMediaUseCase:
    return UploadMediaUseCase(
        storage_port=storage_port,
        unit_of_work_factory=fake_unit_of_work_factory(unit_of_work),
        event_dispatcher=dispatcher,
        repository_factory=fake_repository_factory(repository),
        clock=clock,
    )


@pytest.mark.asyncio
async def test_upload_media_success(
    upload_command: UploadMediaCommand,
    fixed_clock: FixedClock,
) -> None:
    storage_port = FakeStoragePort()
    repository = FakeMediaAssetRepository()
    unit_of_work = FakeUnitOfWork()
    dispatcher = FakeEventDispatcher()
    use_case = build_upload_use_case(
        storage_port=storage_port,
        repository=repository,
        unit_of_work=unit_of_work,
        dispatcher=dispatcher,
        clock=fixed_clock,
    )

    result = await use_case.execute(upload_command)

    assert result.filename == "photo.png"
    assert result.mime_type == "image/png"
    assert result.size == len(upload_command.content)
    assert result.checksum == compute_media_checksum(upload_command.content)
    assert unit_of_work.committed is True
    assert len(repository.saved_assets) == 1
    assert len(storage_port.objects) == 1
    assert len(dispatcher.dispatched_events) == 1
    assert isinstance(dispatcher.dispatched_events[0], MediaUploadedEvent)


@pytest.mark.asyncio
async def test_upload_media_rejects_empty_content() -> None:
    use_case = build_upload_use_case(
        storage_port=FakeStoragePort(),
        repository=FakeMediaAssetRepository(),
        unit_of_work=FakeUnitOfWork(),
        dispatcher=FakeEventDispatcher(),
        clock=FixedClock(datetime(2026, 1, 1, tzinfo=UTC)),
    )

    with pytest.raises(MediaUploadError, match="content must not be empty"):
        await use_case.execute(
            UploadMediaCommand(content=b"", filename="photo.png", mime_type="image/png")
        )


@pytest.mark.asyncio
async def test_upload_media_propagates_storage_failure(
    upload_command: UploadMediaCommand,
    fixed_clock: FixedClock,
) -> None:
    storage_port = FakeStoragePort(fail_put=True)
    dispatcher = FakeEventDispatcher()
    use_case = build_upload_use_case(
        storage_port=storage_port,
        repository=FakeMediaAssetRepository(),
        unit_of_work=FakeUnitOfWork(),
        dispatcher=dispatcher,
        clock=fixed_clock,
    )

    with pytest.raises(StorageOperationError):
        await use_case.execute(upload_command)

    assert storage_port.objects == {}
    assert dispatcher.dispatched_events == []


@pytest.mark.asyncio
async def test_upload_media_compensates_when_repository_save_fails(
    upload_command: UploadMediaCommand,
    fixed_clock: FixedClock,
) -> None:
    storage_port = FakeStoragePort()
    repository = FakeMediaAssetRepository(fail_save=True)
    use_case = build_upload_use_case(
        storage_port=storage_port,
        repository=repository,
        unit_of_work=FakeUnitOfWork(),
        dispatcher=FakeEventDispatcher(),
        clock=fixed_clock,
    )

    with pytest.raises(MediaUploadError, match="persistence"):
        await use_case.execute(upload_command)

    assert storage_port.delete_calls
    assert storage_port.objects == {}


@pytest.mark.asyncio
async def test_upload_media_compensates_when_commit_fails(
    upload_command: UploadMediaCommand,
    fixed_clock: FixedClock,
) -> None:
    storage_port = FakeStoragePort()
    use_case = build_upload_use_case(
        storage_port=storage_port,
        repository=FakeMediaAssetRepository(),
        unit_of_work=FakeUnitOfWork(fail_commit=True),
        dispatcher=FakeEventDispatcher(),
        clock=fixed_clock,
    )

    with pytest.raises(MediaUploadError, match="persistence"):
        await use_case.execute(upload_command)

    assert len(storage_port.delete_calls) == 1
    assert storage_port.objects == {}


@pytest.mark.asyncio
async def test_upload_media_maps_duplicate_checksum(
    upload_command: UploadMediaCommand,
    fixed_clock: FixedClock,
) -> None:
    checksum = compute_media_checksum(upload_command.content)
    storage_port = FakeStoragePort()
    use_case = build_upload_use_case(
        storage_port=storage_port,
        repository=FakeMediaAssetRepository(duplicate_checksums={checksum}),
        unit_of_work=FakeUnitOfWork(),
        dispatcher=FakeEventDispatcher(),
        clock=fixed_clock,
    )

    with pytest.raises(DuplicateMediaError):
        await use_case.execute(upload_command)

    assert storage_port.delete_calls


@pytest.mark.asyncio
async def test_upload_media_dispatches_event_only_on_success(
    upload_command: UploadMediaCommand,
    fixed_clock: FixedClock,
) -> None:
    dispatcher = FakeEventDispatcher()
    use_case = build_upload_use_case(
        storage_port=FakeStoragePort(fail_put=True),
        repository=FakeMediaAssetRepository(),
        unit_of_work=FakeUnitOfWork(),
        dispatcher=dispatcher,
        clock=fixed_clock,
    )

    with pytest.raises(StorageOperationError):
        await use_case.execute(upload_command)

    assert dispatcher.dispatched_events == []
