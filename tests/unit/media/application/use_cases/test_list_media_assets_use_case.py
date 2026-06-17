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
from modules.media.application.queries.list_media_assets_query import (
    ListMediaAssetsQuery,
)
from modules.media.application.use_cases.list_media_assets_use_case import (
    ListMediaAssetsUseCase,
)


@pytest.mark.asyncio
async def test_list_media_assets_returns_paginated_results() -> None:
    first = MediaAssetFactory.create(
        id=uuid7(),
        filename="a.png",
        checksum="checksum-a",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )
    second = MediaAssetFactory.create(
        id=uuid7(),
        filename="b.png",
        checksum="checksum-b",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    repository = FakeMediaAssetRepository()
    repository.saved_assets[first.id] = first
    repository.saved_assets[second.id] = second
    use_case = ListMediaAssetsUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    result = await use_case.execute(ListMediaAssetsQuery(page=1, page_size=20))

    assert result.total == 2
    assert len(result.items) == 2
    assert result.items[0].media_id == first.id
    assert result.items[0].filename == "a.png"
    assert result.items[1].media_id == second.id
    assert result.page == 1
    assert result.page_size == 20
    assert result.pages == 1


@pytest.mark.asyncio
async def test_list_media_assets_excludes_soft_deleted_assets() -> None:
    active = MediaAssetFactory.create(
        id=uuid7(),
        checksum="active-checksum",
    )
    deleted = MediaAssetFactory.build(
        id=uuid7(),
        checksum="deleted-checksum",
        deleted_at=datetime(2026, 2, 1, tzinfo=UTC),
    )
    repository = FakeMediaAssetRepository()
    repository.saved_assets[active.id] = active
    repository.saved_assets[deleted.id] = deleted
    use_case = ListMediaAssetsUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    result = await use_case.execute(ListMediaAssetsQuery(page=1, page_size=20))

    assert result.total == 1
    assert len(result.items) == 1
    assert result.items[0].media_id == active.id
