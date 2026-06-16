from datetime import UTC, datetime

import pytest
from tests.unit.projects.conftest import ProjectFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.projects.infrastructure.repositories.sqlalchemy_project_repository import (  # noqa: E501
    SqlAlchemyProjectRepository,
)
from modules.projects.infrastructure.repositories.sqlalchemy_public_project_read_repository import (  # noqa: E501
    SqlAlchemyPublicProjectReadRepository,
)


@pytest.mark.asyncio
async def test_published_project_visible_by_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    published = ProjectFactory.create_published(
        id=uuid7(),
        slug="published-project",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(published)
        await session.commit()

    async with session_factory() as session:
        read_repository = SqlAlchemyPublicProjectReadRepository(session)
        loaded = await read_repository.get_published_by_slug("published-project")

    assert loaded is not None
    assert loaded.slug == "published-project"
    assert loaded.title == published.title


@pytest.mark.asyncio
async def test_draft_project_not_visible_by_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    draft = ProjectFactory.create_draft(
        id=uuid7(),
        slug="draft-project",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(draft)
        await session.commit()

    async with session_factory() as session:
        read_repository = SqlAlchemyPublicProjectReadRepository(session)
        loaded = await read_repository.get_published_by_slug("draft-project")

    assert loaded is None
