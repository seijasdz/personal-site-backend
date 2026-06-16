from datetime import UTC, datetime
from uuid import uuid4

import pytest
from tests.helpers.observability import FakePerformanceMonitor
from tests.unit.projects.conftest import ProjectFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.projects.domain.value_objects.project_related_project_link import (
    ProjectRelatedProjectLink,
)
from modules.projects.domain.value_objects.project_technology_link import (
    ProjectTechnologyLink,
)
from modules.projects.infrastructure.repositories.sqlalchemy_project_repository import (  # noqa: E501
    SqlAlchemyProjectRepository,
)
from modules.search.application.queries.discovery_queries import GetRelatedProjectsQuery
from modules.search.application.use_cases.get_related_projects_use_case import (
    GetRelatedProjectsUseCase,
)
from modules.search.infrastructure.repositories.sqlalchemy_project_discovery_repository import (  # noqa: E501
    SqlAlchemyProjectDiscoveryRepository,
)
from shared.domain.enums.publication_status import PublicationStatus


class _SessionUnitOfWork:
    def __init__(self, session_factory) -> None:
        self._session_factory = session_factory
        self.session = None
        self._context = None

    async def __aenter__(self):
        self._context = self._session_factory()
        self.session = await self._context.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if self._context is not None:
            await self._context.__aexit__(exc_type, exc, tb)


@pytest.mark.asyncio
async def test_project_discovery_returns_manual_related_published_only(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    source_id = uuid7()
    related_id = uuid7()
    draft_related_id = uuid7()
    technology_id = uuid4()

    source = ProjectFactory.create_published(
        id=source_id,
        slug="source-project",
        title="Source Project",
        technologies=[ProjectTechnologyLink(technology_id=technology_id, display_order=0)],
        related_projects=[
            ProjectRelatedProjectLink(related_project_id=related_id, display_order=0),
            ProjectRelatedProjectLink(
                related_project_id=draft_related_id,
                display_order=1,
            ),
        ],
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    related = ProjectFactory.create_published(
        id=related_id,
        slug="related-project",
        title="Related Project",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )
    draft_related = ProjectFactory.create(
        id=draft_related_id,
        slug="draft-related",
        title="Draft Related",
        created_at=datetime(2026, 1, 3, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        for project in (source, related, draft_related):
            await repository.save(project)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyProjectDiscoveryRepository(session)
        manual = await repository.get_manual_related_projects(source_id, limit=5)

    assert len(manual) == 1
    assert manual[0].id == related_id


@pytest.mark.asyncio
async def test_project_discovery_similarity_uses_technology_overlap(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    source_id = uuid7()
    similar_id = uuid7()
    technology_id = uuid4()

    source = ProjectFactory.create_published(
        id=source_id,
        slug="source-similarity",
        title="Source Similarity",
        technologies=[ProjectTechnologyLink(technology_id=technology_id, display_order=0)],
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    similar = ProjectFactory.create_published(
        id=similar_id,
        slug="similar-project",
        title="Similar Project",
        technologies=[ProjectTechnologyLink(technology_id=technology_id, display_order=0)],
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(source)
        await repository.save(similar)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyProjectDiscoveryRepository(session)
        candidates = await repository.get_similar_project_candidates(source_id, limit=5)

    assert len(candidates) == 1
    assert candidates[0].id == similar_id
    assert candidates[0].shared_technology_count == 1


@pytest.mark.asyncio
async def test_get_related_projects_use_case_excludes_archived_manual(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    source_id = uuid7()
    archived_id = uuid7()

    source = ProjectFactory.create_published(
        id=source_id,
        slug="source-archived-manual",
        title="Source Archived Manual",
        related_projects=[
            ProjectRelatedProjectLink(related_project_id=archived_id, display_order=0)
        ],
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    archived = ProjectFactory.create_published(
        id=archived_id,
        slug="archived-related",
        title="Archived Related",
        publication_status=PublicationStatus.ARCHIVED,
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(source)
        await repository.save(archived)
        await session.commit()

    use_case = GetRelatedProjectsUseCase(
        unit_of_work_factory=lambda: _SessionUnitOfWork(session_factory),
        repository_factory=lambda session: SqlAlchemyProjectDiscoveryRepository(  # noqa: E501
            session
        ),
        performance_monitor=FakePerformanceMonitor(),
    )
    result = await use_case.execute(GetRelatedProjectsQuery(project_id=source_id))

    assert result.items == []
