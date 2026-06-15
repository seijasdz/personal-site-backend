from datetime import UTC, datetime
from uuid import uuid4

import pytest
from tests.unit.certifications.conftest import CertificationFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.certifications.domain.exceptions.certification_errors import (
    DuplicateCertificationSlugError,
)
from modules.certifications.domain.value_objects.certification_technology_link import (
    CertificationTechnologyLink,
)
from modules.certifications.infrastructure.repositories.sqlalchemy_certification_repository import (  # noqa: E501
    SqlAlchemyCertificationRepository,
)


@pytest.mark.asyncio
async def test_repository_save_and_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    certification = CertificationFactory.create(
        id=uuid7(),
        slug="aws",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyCertificationRepository(session)
        await repository.save(certification)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyCertificationRepository(session)
        loaded = await repository.get_by_id(certification.id)

    assert loaded is not None
    assert loaded.slug == "aws"


@pytest.mark.asyncio
async def test_repository_get_by_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    certification = CertificationFactory.create(
        id=uuid7(),
        slug="azure-fundamentals",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyCertificationRepository(session)
        await repository.save(certification)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyCertificationRepository(session)
        loaded = await repository.get_by_slug("azure-fundamentals")

    assert loaded is not None
    assert loaded.id == certification.id


@pytest.mark.asyncio
async def test_repository_enforces_unique_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    first = CertificationFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        title="First",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    second = CertificationFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        title="Second",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyCertificationRepository(session)
        await repository.save(first)
        await session.commit()

    with pytest.raises(DuplicateCertificationSlugError):
        async with session_factory() as session:
            repository = SqlAlchemyCertificationRepository(session)
            await repository.save(second)
            await session.commit()


@pytest.mark.asyncio
async def test_repository_persists_technology_links(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    technology_id = uuid4()
    certification = CertificationFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        technologies=[
            CertificationTechnologyLink(technology_id=technology_id, display_order=0)
        ],
    )

    async with session_factory() as session:
        repository = SqlAlchemyCertificationRepository(session)
        await repository.save(certification)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyCertificationRepository(session)
        loaded = await repository.get_by_id(certification.id)

    assert loaded is not None
    assert len(loaded.technologies) == 1


@pytest.mark.asyncio
async def test_repository_delete_removes_record(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    certification = CertificationFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyCertificationRepository(session)
        await repository.save(certification)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyCertificationRepository(session)
        await repository.delete(certification.id)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyCertificationRepository(session)
        loaded = await repository.get_by_id(certification.id)

    assert loaded is None
