from datetime import UTC, datetime
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker
from tests.unit.auth.conftest import UserFactory
from tests.unit.architecture.conftest import ArchitectureEntryFactory
from tests.unit.technologies.conftest import TechnologyFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from modules.architecture.domain.exceptions.architecture_errors import (
    DuplicateArchitectureEntrySlugError,
)
from modules.architecture.domain.value_objects.architecture_related_entry_link import (
    ArchitectureRelatedEntryLink,
)
from modules.architecture.domain.value_objects.architecture_technology_link import (
    ArchitectureTechnologyLink,
)
from modules.architecture.infrastructure.repositories.sqlalchemy_architecture_entry_repository import (  # noqa: E501
    SqlAlchemyArchitectureEntryRepository,
)
from modules.technologies.infrastructure.repositories.sqlalchemy_technology_repository import (  # noqa: E501
    SqlAlchemyTechnologyRepository,
)


async def _seed_user(session_factory: async_sessionmaker) -> UUID:
    user = UserFactory.create(
        email="architecture-test@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    async with session_factory() as session:
        await SqlAlchemyUserRepository(session).save(user)
        await session.commit()
    return user.id


@pytest.mark.asyncio
async def test_repository_save_and_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        slug="system-design",
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        await repository.save(entry)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        loaded = await repository.get_by_id(entry.id)

    assert loaded is not None
    assert loaded.slug == "system-design"


@pytest.mark.asyncio
async def test_repository_get_by_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        slug="searchable-entry",
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        await repository.save(entry)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        loaded = await repository.get_by_slug("searchable-entry")

    assert loaded is not None
    assert loaded.id == entry.id


@pytest.mark.asyncio
async def test_repository_enforces_unique_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    first = ArchitectureEntryFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        title="First",
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    second = ArchitectureEntryFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        title="Second",
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        await repository.save(first)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        with pytest.raises(DuplicateArchitectureEntrySlugError):
            await repository.save(second)
            await session.commit()


@pytest.mark.asyncio
async def test_repository_persists_join_tables(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    technology = TechnologyFactory.create(
        id=uuid7(),
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    related = ArchitectureEntryFactory.create(
        id=uuid7(),
        slug="related-entry",
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        technologies=[
            ArchitectureTechnologyLink(technology_id=technology.id, display_order=0)
        ],
        related_entries=[
            ArchitectureRelatedEntryLink(related_entry_id=related.id, display_order=0)
        ],
    )

    async with session_factory() as session:
        await SqlAlchemyTechnologyRepository(session).save(technology)
        repository = SqlAlchemyArchitectureEntryRepository(session)
        await repository.save(related)
        await repository.save(entry)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        loaded = await repository.get_by_id(entry.id)

    assert loaded is not None
    assert len(loaded.technologies) == 1
    assert len(loaded.related_entries) == 1


@pytest.mark.asyncio
async def test_repository_soft_delete_excludes_from_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        await repository.save(entry)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        loaded = await repository.get_by_id(entry.id)
        assert loaded is not None
        loaded.soft_delete(
            at=datetime(2026, 1, 2, tzinfo=UTC),
            deleted_by=user_id,
        )
        await repository.save(loaded)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        loaded = await repository.get_by_id(entry.id)

    assert loaded is None


@pytest.mark.asyncio
async def test_repository_generates_search_vector(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        title="Search Title",
        summary="Search Summary",
        content="Search Content",
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        await repository.save(entry)
        await session.commit()

    async with session_factory() as session:
        result = await session.execute(
            text(
                "SELECT search_vector IS NOT NULL "
                "FROM architecture_entries WHERE id = :architecture_entry_id"
            ),
            {"architecture_entry_id": entry.id},
        )

    assert result.scalar_one() is True


@pytest.mark.asyncio
async def test_repository_exists_returns_false_for_deleted_entry(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        deleted_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        await repository.save(entry)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        exists = await repository.exists(entry.id)

    assert exists is False
