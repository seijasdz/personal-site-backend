from datetime import UTC, datetime

import pytest
from tests.unit.services.conftest import ServiceFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.services.domain.exceptions.service_errors import DuplicateServiceSlugError
from modules.services.infrastructure.repositories.sqlalchemy_service_repository import (  # noqa: E501
    SqlAlchemyServiceRepository,
)


@pytest.mark.asyncio
async def test_repository_save_and_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    service = ServiceFactory.create(
        id=uuid7(),
        slug="backend",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyServiceRepository(session)
        await repository.save(service)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyServiceRepository(session)
        loaded = await repository.get_by_id(service.id)

    assert loaded is not None
    assert loaded.slug == "backend"


@pytest.mark.asyncio
async def test_repository_get_by_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    service = ServiceFactory.create(
        id=uuid7(),
        slug="cloud",
        title="Cloud",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyServiceRepository(session)
        await repository.save(service)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyServiceRepository(session)
        loaded = await repository.get_by_slug("cloud")

    assert loaded is not None
    assert loaded.id == service.id


@pytest.mark.asyncio
async def test_repository_enforces_unique_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    first = ServiceFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        title="First",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    second = ServiceFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        title="Second",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyServiceRepository(session)
        await repository.save(first)
        await session.commit()

    with pytest.raises(DuplicateServiceSlugError):
        async with session_factory() as session:
            repository = SqlAlchemyServiceRepository(session)
            await repository.save(second)
            await session.commit()


@pytest.mark.asyncio
async def test_repository_delete_removes_record(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    service = ServiceFactory.create(
        id=uuid7(),
        slug="to-delete",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyServiceRepository(session)
        await repository.save(service)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyServiceRepository(session)
        await repository.delete(service.id)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyServiceRepository(session)
        loaded = await repository.get_by_id(service.id)

    assert loaded is None


@pytest.mark.asyncio
async def test_repository_list_services_orders_by_display_order(db_engine) -> None:
    from core.database.pagination import PageRequest

    session_factory = create_session_factory(db_engine)
    second = ServiceFactory.create(
        id=uuid7(),
        slug="second",
        title="Second",
        display_order=2,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    first = ServiceFactory.create(
        id=uuid7(),
        slug="first",
        title="First",
        display_order=1,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyServiceRepository(session)
        await repository.save(second)
        await repository.save(first)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyServiceRepository(session)
        result = await repository.list_services(PageRequest(page=1, page_size=20))

    assert result.total == 2
    assert result.items[0].slug == "first"
    assert result.items[1].slug == "second"
