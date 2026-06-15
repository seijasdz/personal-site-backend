from datetime import UTC, datetime
from uuid import uuid4

import pytest
from tests.unit.services.application.fakes import (
    FakeServiceRepository,
    FakeUnitOfWork,
    fake_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.services.conftest import ServiceFactory

from core.uuid7 import uuid7
from modules.services.application.commands.service_commands import (
    CreateServiceCommand,
    DeleteServiceCommand,
    UpdateServiceCommand,
)
from modules.services.application.exceptions.service_application_errors import (
    ServiceNotFoundError,
)
from modules.services.application.queries.service_queries import (
    GetServiceQuery,
    ListServicesQuery,
)
from modules.services.application.use_cases.create_service_use_case import (
    CreateServiceUseCase,
)
from modules.services.application.use_cases.delete_service_use_case import (
    DeleteServiceUseCase,
)
from modules.services.application.use_cases.service_query_use_cases import (
    GetServiceUseCase,
    ListServicesUseCase,
)
from modules.services.application.use_cases.update_service_use_case import (
    UpdateServiceUseCase,
)
from modules.services.domain.exceptions.service_errors import DuplicateServiceSlugError


class FixedClock:
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(datetime(2026, 1, 1, tzinfo=UTC))


@pytest.mark.asyncio
async def test_create_service_success(fixed_clock: FixedClock) -> None:
    actor_id = uuid4()
    use_case = CreateServiceUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeServiceRepository()),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        CreateServiceCommand(
            title="Backend Development",
            summary="Summary",
            description="Description",
            icon_key="backend",
            display_order=0,
            is_active=True,
            actor_id=actor_id,
            slug="backend",
        )
    )

    assert result.title == "Backend Development"
    assert result.slug == "backend"
    assert result.created_by == actor_id


@pytest.mark.asyncio
async def test_create_service_maps_duplicate_slug(fixed_clock: FixedClock) -> None:
    existing = ServiceFactory.create(slug="backend")
    repository = FakeServiceRepository(services={existing.id: existing})
    use_case = CreateServiceUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        clock=fixed_clock,
    )

    with pytest.raises(DuplicateServiceSlugError):
        await use_case.execute(
            CreateServiceCommand(
                title="Other",
                summary="Summary",
                description="Description",
                icon_key="other",
                display_order=1,
                is_active=True,
                actor_id=uuid4(),
                slug="backend",
            )
        )


@pytest.mark.asyncio
async def test_get_service_raises_not_found() -> None:
    use_case = GetServiceUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeServiceRepository()),
    )

    with pytest.raises(ServiceNotFoundError):
        await use_case.execute(GetServiceQuery(service_id=uuid7()))


@pytest.mark.asyncio
async def test_update_service_success(fixed_clock: FixedClock) -> None:
    service = ServiceFactory.create(slug="backend", title="Backend")
    repository = FakeServiceRepository(services={service.id: service})
    use_case = UpdateServiceUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        UpdateServiceCommand(
            service_id=service.id,
            title="Cloud",
            summary="Updated summary",
            description="Updated description",
            icon_key="cloud",
            display_order=2,
            is_active=False,
            actor_id=service.created_by,
            slug="cloud",
        )
    )

    assert result.title == "Cloud"
    assert result.is_active is False


@pytest.mark.asyncio
async def test_delete_service_hard_deletes(fixed_clock: FixedClock) -> None:
    service = ServiceFactory.create()
    repository = FakeServiceRepository(services={service.id: service})
    use_case = DeleteServiceUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    await use_case.execute(
        DeleteServiceCommand(
            service_id=service.id,
            actor_id=service.created_by,
        )
    )

    assert repository.deleted_ids == [service.id]
    assert service.id not in repository.saved


@pytest.mark.asyncio
async def test_list_services_returns_paginated_items() -> None:
    first = ServiceFactory.create(slug="backend", display_order=0)
    second = ServiceFactory.create(slug="cloud", display_order=1, title="Cloud")
    repository = FakeServiceRepository(services={first.id: first, second.id: second})
    use_case = ListServicesUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    result = await use_case.execute(ListServicesQuery(page=1, page_size=20))

    assert result.total == 2
    assert result.items[0].slug == "backend"
