from datetime import UTC, datetime

import pytest
from sqlalchemy.exc import IntegrityError
from tests.unit.media.conftest import MediaAssetFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.media.infrastructure.database.media_asset_model import MediaAssetModel
from modules.media.infrastructure.repositories.sqlalchemy_media_asset_repository import (  # noqa: E501
    SqlAlchemyMediaAssetRepository,
)
from shared.domain.enums.publication_status import PublicationStatus


@pytest.mark.asyncio
async def test_repository_save_and_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    media_asset = MediaAssetFactory.create(
        id=uuid7(),
        checksum="repo-save-checksum",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        await repository.save(media_asset)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        loaded = await repository.get_by_id(media_asset.id)

    assert loaded is not None
    assert loaded.id == media_asset.id
    assert loaded.filename == media_asset.filename
    assert loaded.checksum == "repo-save-checksum"


@pytest.mark.asyncio
async def test_repository_update_persists_soft_delete_state(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    media_asset = MediaAssetFactory.create(
        id=uuid7(),
        checksum="repo-update-checksum",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        await repository.save(media_asset)
        await session.commit()

    deleted_at = datetime(2026, 2, 1, tzinfo=UTC)
    media_asset.soft_delete(at=deleted_at)

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        await repository.save(media_asset)
        await session.commit()

    async with session_factory() as session:
        model = await session.get(MediaAssetModel, media_asset.id)

    assert model is not None
    assert model.deleted_at == deleted_at
    assert model.updated_at == deleted_at
    assert model.filename == media_asset.filename


@pytest.mark.asyncio
async def test_repository_soft_delete_excludes_asset_from_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    media_asset = MediaAssetFactory.create(
        id=uuid7(),
        checksum="repo-soft-delete-checksum",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        await repository.save(media_asset)
        await session.commit()

    deleted_at = datetime(2026, 2, 1, tzinfo=UTC)
    media_asset.soft_delete(at=deleted_at)

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        await repository.save(media_asset)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        loaded = await repository.get_by_id(media_asset.id)

    assert loaded is None


@pytest.mark.asyncio
async def test_repository_list_media_assets_excludes_soft_deleted(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    active_asset = MediaAssetFactory.create(
        id=uuid7(),
        filename="active.png",
        checksum="list-active-checksum",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )
    deleted_asset = MediaAssetFactory.create(
        id=uuid7(),
        filename="deleted.png",
        checksum="list-deleted-checksum",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        await repository.save(active_asset)
        await repository.save(deleted_asset)
        await session.commit()

    deleted_asset.soft_delete(at=datetime(2026, 2, 1, tzinfo=UTC))

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        await repository.save(deleted_asset)
        await session.commit()

    from core.database.pagination import PageRequest

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        page = await repository.list_media_assets(PageRequest(page=1, page_size=20))

    assert page.total == 1
    assert len(page.items) == 1
    assert page.items[0].id == active_asset.id
    assert page.items[0].filename == "active.png"


@pytest.mark.asyncio
async def test_repository_get_published_by_id_returns_only_published(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    published_asset = MediaAssetFactory.build(
        id=uuid7(),
        filename="published.png",
        checksum="repo-published-checksum",
        publication_status=PublicationStatus.PUBLISHED,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    draft_asset = MediaAssetFactory.create(
        id=uuid7(),
        filename="draft.png",
        checksum="repo-draft-checksum",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        await repository.save(published_asset)
        await repository.save(draft_asset)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        loaded_published = await repository.get_published_by_id(published_asset.id)
        loaded_draft = await repository.get_published_by_id(draft_asset.id)

    assert loaded_published is not None
    assert loaded_published.id == published_asset.id
    assert loaded_draft is None


@pytest.mark.asyncio
async def test_repository_enforces_unique_checksum(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    first_asset = MediaAssetFactory.create(
        id=uuid7(),
        checksum="duplicate-checksum",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    second_asset = MediaAssetFactory.create(
        id=uuid7(),
        storage_path="media/duplicate.png",
        filename="duplicate.png",
        checksum="duplicate-checksum",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyMediaAssetRepository(session)
        await repository.save(first_asset)
        await session.commit()

    with pytest.raises(IntegrityError):
        async with session_factory() as session:
            repository = SqlAlchemyMediaAssetRepository(session)
            await repository.save(second_asset)
            await session.commit()
