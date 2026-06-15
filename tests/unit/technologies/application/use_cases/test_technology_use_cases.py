from datetime import UTC, datetime
from uuid import uuid4

import pytest
from tests.unit.technologies.application.fakes import (
    FakeMediaAssetExistencePort,
    FakeTechnologyRepository,
    FakeUnitOfWork,
    fake_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.technologies.conftest import TechnologyFactory

from core.uuid7 import uuid7
from modules.technologies.application.commands.technology_commands import (
    CreateTechnologyCommand,
    DeleteTechnologyCommand,
    UpdateTechnologyCommand,
)
from modules.technologies.application.exceptions.technology_application_errors import (
    MediaReferenceNotFoundError,
    TechnologyNotFoundError,
)
from modules.technologies.application.queries.technology_queries import (
    GetTechnologyQuery,
    ListTechnologiesQuery,
)
from modules.technologies.application.use_cases.create_technology_use_case import (
    CreateTechnologyUseCase,
)
from modules.technologies.application.use_cases.delete_technology_use_case import (
    DeleteTechnologyUseCase,
)
from modules.technologies.application.use_cases.technology_query_use_cases import (
    GetTechnologyUseCase,
    ListTechnologiesUseCase,
)
from modules.technologies.application.use_cases.update_technology_use_case import (
    UpdateTechnologyUseCase,
)
from modules.technologies.domain.exceptions.technology_errors import (
    DuplicateTechnologySlugError,
)
from shared.domain.enums.technology_category import TechnologyCategory


class FixedClock:
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(datetime(2026, 1, 1, tzinfo=UTC))


@pytest.mark.asyncio
async def test_create_technology_success(fixed_clock: FixedClock) -> None:
    actor_id = uuid4()
    use_case = CreateTechnologyUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeTechnologyRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        CreateTechnologyCommand(
            name="Python",
            category=TechnologyCategory.LANGUAGE,
            actor_id=actor_id,
            slug="python",
        )
    )

    assert result.name == "Python"
    assert result.slug == "python"
    assert result.created_by == actor_id


@pytest.mark.asyncio
async def test_create_technology_rejects_missing_media(fixed_clock: FixedClock) -> None:
    media_id = uuid7()
    use_case = CreateTechnologyUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeTechnologyRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(MediaReferenceNotFoundError):
        await use_case.execute(
            CreateTechnologyCommand(
                name="Python",
                category=TechnologyCategory.LANGUAGE,
                actor_id=uuid4(),
                icon_media_id=media_id,
            )
        )


@pytest.mark.asyncio
async def test_create_technology_maps_duplicate_slug(fixed_clock: FixedClock) -> None:
    existing = TechnologyFactory.create(slug="python", name="Python Existing")
    repository = FakeTechnologyRepository(technologies={existing.id: existing})
    use_case = CreateTechnologyUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(DuplicateTechnologySlugError):
        await use_case.execute(
            CreateTechnologyCommand(
                name="Python",
                category=TechnologyCategory.LANGUAGE,
                actor_id=uuid4(),
                slug="python",
            )
        )


@pytest.mark.asyncio
async def test_get_technology_raises_not_found() -> None:
    use_case = GetTechnologyUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeTechnologyRepository()),
    )

    with pytest.raises(TechnologyNotFoundError):
        await use_case.execute(GetTechnologyQuery(technology_id=uuid7()))


@pytest.mark.asyncio
async def test_update_technology_success(fixed_clock: FixedClock) -> None:
    technology = TechnologyFactory.create()
    repository = FakeTechnologyRepository(technologies={technology.id: technology})
    use_case = UpdateTechnologyUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        UpdateTechnologyCommand(
            technology_id=technology.id,
            name="FastAPI",
            category=TechnologyCategory.FRAMEWORK,
            actor_id=technology.created_by,
            slug="fastapi",
        )
    )

    assert result.name == "FastAPI"
    assert result.slug == "fastapi"


@pytest.mark.asyncio
async def test_delete_technology_soft_deletes(fixed_clock: FixedClock) -> None:
    technology = TechnologyFactory.create()
    repository = FakeTechnologyRepository(technologies={technology.id: technology})
    unit_of_work = FakeUnitOfWork()
    use_case = DeleteTechnologyUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(unit_of_work),
        repository_factory=fake_repository_factory(repository),
        clock=fixed_clock,
    )

    await use_case.execute(
        DeleteTechnologyCommand(
            technology_id=technology.id,
            actor_id=technology.created_by,
        )
    )

    assert unit_of_work.committed is True
    assert repository.saved[technology.id].is_deleted is True


@pytest.mark.asyncio
async def test_list_technologies_returns_paginated_items() -> None:
    first = TechnologyFactory.create(name="Alpha", slug="alpha")
    second = TechnologyFactory.create(name="Beta", slug="beta")
    repository = FakeTechnologyRepository(
        technologies={first.id: first, second.id: second}
    )
    use_case = ListTechnologiesUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    result = await use_case.execute(ListTechnologiesQuery(page=1, page_size=20))

    assert result.total == 2
    assert len(result.items) == 2
