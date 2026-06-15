from datetime import UTC, date, datetime
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError
from tests.unit.experience.conftest import ExperienceEntryFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.experience.domain.value_objects.experience_technology_link import (
    ExperienceTechnologyLink,
)
from modules.experience.infrastructure.repositories.sqlalchemy_experience_entry_repository import (  # noqa: E501
    SqlAlchemyExperienceEntryRepository,
)


@pytest.mark.asyncio
async def test_repository_save_and_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    entry = ExperienceEntryFactory.create(
        id=uuid7(),
        company="Acme Corp",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyExperienceEntryRepository(session)
        await repository.save(entry)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyExperienceEntryRepository(session)
        loaded = await repository.get_by_id(entry.id)

    assert loaded is not None
    assert loaded.company == "Acme Corp"


@pytest.mark.asyncio
async def test_repository_persists_technology_links(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    technology_id = uuid4()
    entry = ExperienceEntryFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        technologies=[
            ExperienceTechnologyLink(technology_id=technology_id, display_order=0)
        ],
    )

    async with session_factory() as session:
        repository = SqlAlchemyExperienceEntryRepository(session)
        await repository.save(entry)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyExperienceEntryRepository(session)
        loaded = await repository.get_by_id(entry.id)

    assert loaded is not None
    assert len(loaded.technologies) == 1
    assert loaded.technologies[0].technology_id == technology_id


@pytest.mark.asyncio
async def test_repository_enforces_current_end_date_constraint(db_engine) -> None:
    from uuid import uuid4

    from modules.experience.infrastructure.database.experience_entry_model import (
        ExperienceEntryModel,
    )

    session_factory = create_session_factory(db_engine)
    actor_id = uuid4()
    model = ExperienceEntryModel(
        id=uuid7(),
        company="Acme Corp",
        company_url=None,
        position="Engineer",
        description="Description",
        start_date=date(2024, 1, 1),
        end_date=date(2025, 1, 1),
        is_current=True,
        display_order=0,
        logo_media_id=None,
        created_by=actor_id,
        updated_by=actor_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        updated_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    with pytest.raises(IntegrityError):
        async with session_factory() as session:
            session.add(model)
            await session.commit()


@pytest.mark.asyncio
async def test_repository_delete_removes_record(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    entry = ExperienceEntryFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyExperienceEntryRepository(session)
        await repository.save(entry)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyExperienceEntryRepository(session)
        await repository.delete(entry.id)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyExperienceEntryRepository(session)
        loaded = await repository.get_by_id(entry.id)

    assert loaded is None


@pytest.mark.asyncio
async def test_repository_list_entries_orders_by_display_order(db_engine) -> None:
    from core.database.pagination import PageRequest

    session_factory = create_session_factory(db_engine)
    second = ExperienceEntryFactory.create(
        id=uuid7(),
        company="Second",
        display_order=2,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    first = ExperienceEntryFactory.create(
        id=uuid7(),
        company="First",
        display_order=1,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyExperienceEntryRepository(session)
        await repository.save(second)
        await repository.save(first)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyExperienceEntryRepository(session)
        result = await repository.list_entries(PageRequest(page=1, page_size=20))

    assert result.total == 2
    assert result.items[0].company == "First"
