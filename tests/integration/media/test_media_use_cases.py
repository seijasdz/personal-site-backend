import pytest
from tests.helpers.storage import read_storage_object

from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from infra.events.in_process_event_dispatcher import InProcessEventDispatcher
from modules.media.application.commands.upload_media_command import UploadMediaCommand
from modules.media.application.exceptions.media_application_errors import (
    DuplicateMediaError,
)
from modules.media.application.queries.get_media_query import GetMediaQuery
from modules.media.application.use_cases.get_media_use_case import GetMediaUseCase
from modules.media.application.use_cases.upload_media_use_case import UploadMediaUseCase
from modules.media.domain.repositories.media_asset_repository import (
    MediaAssetRepository,
)
from modules.media.infrastructure.repositories.sqlalchemy_media_asset_repository import (  # noqa: E501
    SqlAlchemyMediaAssetRepository,
)


def _media_repository_factory(session: object) -> MediaAssetRepository:
    return SqlAlchemyMediaAssetRepository(session)  # type: ignore[arg-type]


def build_upload_use_case(db_engine, storage_provider) -> UploadMediaUseCase:
    session_factory = create_session_factory(db_engine)

    return UploadMediaUseCase(
        storage_port=storage_provider,
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        event_dispatcher=InProcessEventDispatcher(),
        repository_factory=_media_repository_factory,
    )


def build_get_use_case(db_engine, storage_provider) -> GetMediaUseCase:
    session_factory = create_session_factory(db_engine)

    return GetMediaUseCase(
        storage_port=storage_provider,
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_media_repository_factory,
    )


@pytest.mark.asyncio
async def test_upload_and_get_media_round_trip(
    db_engine,
    storage_provider,
) -> None:
    upload_use_case = build_upload_use_case(db_engine, storage_provider)
    get_use_case = build_get_use_case(db_engine, storage_provider)
    content = b"integration-upload-content"

    upload_result = await upload_use_case.execute(
        UploadMediaCommand(
            content=content,
            filename="integration.png",
            mime_type="image/png",
            metadata={"source": "integration"},
        )
    )

    get_result = await get_use_case.execute(
        GetMediaQuery(media_id=upload_result.media_id)
    )

    assert get_result.media_id == upload_result.media_id
    assert get_result.storage_path == upload_result.storage_path
    assert get_result.checksum == upload_result.checksum
    assert await read_storage_object(get_result.storage_object) == content


@pytest.mark.asyncio
async def test_upload_media_enforces_unique_checksum(
    db_engine,
    storage_provider,
) -> None:
    upload_use_case = build_upload_use_case(db_engine, storage_provider)
    command = UploadMediaCommand(
        content=b"duplicate-content",
        filename="first.png",
        mime_type="image/png",
    )

    await upload_use_case.execute(command)

    with pytest.raises(DuplicateMediaError):
        await upload_use_case.execute(
            UploadMediaCommand(
                content=b"duplicate-content",
                filename="second.png",
                mime_type="image/png",
            )
        )


@pytest.mark.asyncio
async def test_upload_media_commits_through_unit_of_work(
    db_engine,
    storage_provider,
) -> None:
    upload_use_case = build_upload_use_case(db_engine, storage_provider)
    upload_result = await upload_use_case.execute(
        UploadMediaCommand(
            content=b"committed-content",
            filename="committed.png",
            mime_type="image/png",
        )
    )

    session_factory = create_session_factory(db_engine)
    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        loaded = await repository.get_by_id(upload_result.media_id)

    assert loaded is not None
    assert loaded.checksum == upload_result.checksum
