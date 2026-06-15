from datetime import UTC, datetime

import pytest
from tests.unit.technologies.conftest import TechnologyFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.technologies.domain.exceptions.technology_errors import (
    DuplicateTechnologySlugError,
)
from modules.technologies.infrastructure.repositories.sqlalchemy_technology_repository import (  # noqa: E501
    SqlAlchemyTechnologyRepository,
)


@pytest.mark.asyncio
async def test_repository_save_and_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    technology = TechnologyFactory.create(
        id=uuid7(),
        name="Python",
        slug="python",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyTechnologyRepository(session)
        await repository.save(technology)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyTechnologyRepository(session)
        loaded = await repository.get_by_id(technology.id)

    assert loaded is not None
    assert loaded.slug == "python"


@pytest.mark.asyncio
async def test_repository_get_by_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    technology = TechnologyFactory.create(
        id=uuid7(),
        slug="fastapi",
        name="FastAPI",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyTechnologyRepository(session)
        await repository.save(technology)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyTechnologyRepository(session)
        loaded = await repository.get_by_slug("fastapi")

    assert loaded is not None
    assert loaded.id == technology.id


@pytest.mark.asyncio
async def test_repository_soft_delete_excludes_from_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    technology = TechnologyFactory.create(
        id=uuid7(),
        slug="deleted-tech",
        name="Deleted Tech",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyTechnologyRepository(session)
        await repository.save(technology)
        await session.commit()

    deleted_at = datetime(2026, 2, 1, tzinfo=UTC)
    technology.soft_delete(at=deleted_at, deleted_by=technology.created_by)

    async with session_factory() as session:
        repository = SqlAlchemyTechnologyRepository(session)
        await repository.save(technology)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyTechnologyRepository(session)
        loaded = await repository.get_by_id(technology.id)

    assert loaded is None


@pytest.mark.asyncio
async def test_repository_enforces_unique_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    first = TechnologyFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        name="First",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    second = TechnologyFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        name="Second",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyTechnologyRepository(session)
        await repository.save(first)
        await session.commit()

    with pytest.raises(DuplicateTechnologySlugError):
        async with session_factory() as session:
            repository = SqlAlchemyTechnologyRepository(session)
            await repository.save(second)
            await session.commit()


@pytest.mark.asyncio
async def test_repository_list_active_excludes_deleted(db_engine) -> None:
    from core.database.pagination import PageRequest

    session_factory = create_session_factory(db_engine)
    active = TechnologyFactory.create(
        id=uuid7(),
        slug="active",
        name="Active",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    deleted = TechnologyFactory.create(
        id=uuid7(),
        slug="deleted",
        name="Deleted",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    deleted.soft_delete(
        at=datetime(2026, 2, 1, tzinfo=UTC),
        deleted_by=deleted.created_by,
    )

    async with session_factory() as session:
        repository = SqlAlchemyTechnologyRepository(session)
        await repository.save(active)
        await repository.save(deleted)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyTechnologyRepository(session)
        result = await repository.list_active(PageRequest(page=1, page_size=20))

    assert result.total == 1
    assert result.items[0].slug == "active"
