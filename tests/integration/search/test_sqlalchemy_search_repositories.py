from datetime import UTC, datetime

import pytest
from tests.unit.projects.conftest import ProjectFactory

from core.database.pagination import PageRequest
from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.projects.infrastructure.repositories.sqlalchemy_project_repository import (  # noqa: E501
    SqlAlchemyProjectRepository,
)
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.value_objects.search_criteria import SearchCriteria
from modules.search.infrastructure.repositories.sqlalchemy_project_search_repository import (  # noqa: E501
    SqlAlchemyProjectSearchRepository,
)
from modules.search.infrastructure.repositories.sqlalchemy_search_repository import (
    SqlAlchemySearchRepository,
)
from shared.domain.enums.publication_status import PublicationStatus


@pytest.mark.asyncio
async def test_project_search_returns_only_published_matches(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    published = ProjectFactory.create_published(
        id=uuid7(),
        title="Searchable Portfolio Platform",
        slug="searchable-portfolio",
        summary="Platform summary for search.",
        description="Detailed searchable project description.",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    draft = ProjectFactory.create(
        id=uuid7(),
        title="Searchable Draft Platform",
        slug="searchable-draft",
        summary="Draft platform summary.",
        description="Draft searchable project description.",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )
    archived = ProjectFactory.create_published(
        id=uuid7(),
        title="Searchable Archived Platform",
        slug="searchable-archived",
        summary="Archived platform summary.",
        description="Archived searchable project description.",
        publication_status=PublicationStatus.ARCHIVED,
        created_at=datetime(2026, 1, 3, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        for project in (published, draft, archived):
            await repository.save(project)
        await session.commit()

    criteria = SearchCriteria(
        query="searchable",
        page_request=PageRequest(page=1, page_size=20),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectSearchRepository(session)
        page = await repository.search(criteria)

    assert page.total == 1
    assert len(page.items) == 1
    assert page.items[0].id == published.id
    assert page.items[0].content_type == SearchContentType.PROJECT
    assert page.items[0].rank > 0


@pytest.mark.asyncio
async def test_project_search_supports_featured_filter(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    featured = ProjectFactory.create_published(
        id=uuid7(),
        title="Featured Search Platform",
        slug="featured-search",
        summary="Featured platform summary.",
        description="Featured searchable project description.",
        is_featured=True,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    regular = ProjectFactory.create_published(
        id=uuid7(),
        title="Regular Search Platform",
        slug="regular-search",
        summary="Regular platform summary.",
        description="Regular searchable project description.",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(featured)
        await repository.save(regular)
        await session.commit()

    criteria = SearchCriteria(
        query="search",
        page_request=PageRequest(page=1, page_size=20),
        featured_only=True,
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectSearchRepository(session)
        page = await repository.search(criteria)

    assert page.total == 1
    assert page.items[0].id == featured.id


@pytest.mark.asyncio
async def test_global_search_paginates_union_results(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    first = ProjectFactory.create_published(
        id=uuid7(),
        title="Alpha Search Platform",
        slug="alpha-search",
        summary="Alpha summary.",
        description="Alpha searchable description.",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    second = ProjectFactory.create_published(
        id=uuid7(),
        title="Beta Search Platform",
        slug="beta-search",
        summary="Beta summary.",
        description="Beta searchable description.",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(first)
        await repository.save(second)
        await session.commit()

    criteria = SearchCriteria(
        query="search",
        page_request=PageRequest(page=1, page_size=1),
        content_types=frozenset({SearchContentType.PROJECT}),
    )

    async with session_factory() as session:
        repository = SqlAlchemySearchRepository(session)
        page = await repository.search(criteria)

    assert page.total == 2
    assert len(page.items) == 1
    assert page.pages == 2
