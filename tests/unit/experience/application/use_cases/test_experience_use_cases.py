from datetime import UTC, date, datetime
from uuid import uuid4

import pytest
from tests.unit.experience.application.fakes import (
    FakeExperienceEntryRepository,
    FakeMediaAssetExistencePort,
    FakeTechnologyExistencePort,
    FakeUnitOfWork,
    fake_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.experience.conftest import ExperienceEntryFactory

from core.uuid7 import uuid7
from modules.experience.application.commands.experience_commands import (
    CreateExperienceEntryCommand,
    DeleteExperienceEntryCommand,
    ExperienceTechnologyCommand,
    UpdateExperienceEntryCommand,
)
from modules.experience.application.exceptions.experience_application_errors import (
    ExperienceNotFoundError,
    MediaReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.experience.application.queries.experience_queries import (
    GetExperienceEntryQuery,
    ListExperienceEntriesQuery,
)
from modules.experience.application.use_cases.create_experience_entry_use_case import (
    CreateExperienceEntryUseCase,
)
from modules.experience.application.use_cases.delete_experience_entry_use_case import (
    DeleteExperienceEntryUseCase,
)
from modules.experience.application.use_cases.experience_query_use_cases import (
    GetExperienceEntryUseCase,
    ListExperienceEntriesUseCase,
)
from modules.experience.application.use_cases.update_experience_entry_use_case import (
    UpdateExperienceEntryUseCase,
)
from modules.experience.domain.exceptions.experience_errors import (
    DuplicateExperienceTechnologyError,
)


class FixedClock:
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(datetime(2026, 1, 1, tzinfo=UTC))


@pytest.mark.asyncio
async def test_create_experience_success(fixed_clock: FixedClock) -> None:
    actor_id = uuid4()
    technology_id = uuid4()
    use_case = CreateExperienceEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeExperienceEntryRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort({technology_id}),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        CreateExperienceEntryCommand(
            company="Acme Corp",
            position="Engineer",
            description="Description",
            start_date=date(2024, 1, 1),
            is_current=True,
            display_order=0,
            actor_id=actor_id,
            technologies=[
                ExperienceTechnologyCommand(
                    technology_id=technology_id,
                    display_order=0,
                )
            ],
        )
    )

    assert result.company == "Acme Corp"
    assert len(result.technologies) == 1


@pytest.mark.asyncio
async def test_create_experience_rejects_missing_media(fixed_clock: FixedClock) -> None:
    use_case = CreateExperienceEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeExperienceEntryRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(MediaReferenceNotFoundError):
        await use_case.execute(
            CreateExperienceEntryCommand(
                company="Acme Corp",
                position="Engineer",
                description="Description",
                start_date=date(2024, 1, 1),
                is_current=True,
                display_order=0,
                actor_id=uuid4(),
                logo_media_id=uuid4(),
            )
        )


@pytest.mark.asyncio
async def test_create_experience_rejects_missing_technology(
    fixed_clock: FixedClock,
) -> None:
    use_case = CreateExperienceEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeExperienceEntryRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(TechnologyReferenceNotFoundError):
        await use_case.execute(
            CreateExperienceEntryCommand(
                company="Acme Corp",
                position="Engineer",
                description="Description",
                start_date=date(2024, 1, 1),
                is_current=True,
                display_order=0,
                actor_id=uuid4(),
                technologies=[
                    ExperienceTechnologyCommand(
                        technology_id=uuid4(),
                        display_order=0,
                    )
                ],
            )
        )


@pytest.mark.asyncio
async def test_create_experience_rejects_duplicate_technologies(
    fixed_clock: FixedClock,
) -> None:
    technology_id = uuid4()
    use_case = CreateExperienceEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeExperienceEntryRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort({technology_id}),
        clock=fixed_clock,
    )

    with pytest.raises(DuplicateExperienceTechnologyError):
        await use_case.execute(
            CreateExperienceEntryCommand(
                company="Acme Corp",
                position="Engineer",
                description="Description",
                start_date=date(2024, 1, 1),
                is_current=True,
                display_order=0,
                actor_id=uuid4(),
                technologies=[
                    ExperienceTechnologyCommand(
                        technology_id=technology_id,
                        display_order=0,
                    ),
                    ExperienceTechnologyCommand(
                        technology_id=technology_id,
                        display_order=1,
                    ),
                ],
            )
        )


@pytest.mark.asyncio
async def test_get_experience_raises_not_found() -> None:
    use_case = GetExperienceEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeExperienceEntryRepository()),
    )

    with pytest.raises(ExperienceNotFoundError):
        await use_case.execute(GetExperienceEntryQuery(experience_id=uuid7()))


@pytest.mark.asyncio
async def test_update_experience_success(fixed_clock: FixedClock) -> None:
    entry = ExperienceEntryFactory.create(is_current=True)
    repository = FakeExperienceEntryRepository(entries={entry.id: entry})
    use_case = UpdateExperienceEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        UpdateExperienceEntryCommand(
            experience_id=entry.id,
            company="Beta Corp",
            position="Lead Engineer",
            description="Updated",
            start_date=date(2023, 1, 1),
            end_date=date(2025, 1, 1),
            is_current=False,
            display_order=1,
            actor_id=entry.created_by,
        )
    )

    assert result.company == "Beta Corp"
    assert result.is_current is False


@pytest.mark.asyncio
async def test_delete_experience_hard_deletes() -> None:
    entry = ExperienceEntryFactory.create()
    repository = FakeExperienceEntryRepository(entries={entry.id: entry})
    use_case = DeleteExperienceEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    await use_case.execute(
        DeleteExperienceEntryCommand(
            experience_id=entry.id,
            actor_id=entry.created_by,
        )
    )

    assert repository.deleted_ids == [entry.id]


@pytest.mark.asyncio
async def test_list_experiences_returns_paginated_items() -> None:
    first = ExperienceEntryFactory.create(display_order=0, company="First")
    second = ExperienceEntryFactory.create(display_order=1, company="Second")
    repository = FakeExperienceEntryRepository(
        entries={first.id: first, second.id: second}
    )
    use_case = ListExperienceEntriesUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    result = await use_case.execute(ListExperienceEntriesQuery(page=1, page_size=20))

    assert result.total == 2
    assert result.items[0].company == "First"
