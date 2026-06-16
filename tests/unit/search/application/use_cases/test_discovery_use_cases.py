from datetime import UTC, datetime

import pytest
from tests.helpers.observability import FakePerformanceMonitor

from core.uuid7 import uuid7
from modules.search.application.exceptions.search_application_errors import (
    InvalidSearchQueryError,
)
from modules.search.application.mappers.discovery_application_mapper import (
    DiscoveryApplicationMapper,
)
from modules.search.application.queries.discovery_queries import GetRelatedProjectsQuery
from modules.search.application.use_cases.get_related_projects_use_case import (
    GetRelatedProjectsUseCase,
)
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.discovery_candidate import DiscoveryCandidate
from modules.search.domain.read_models.related_content_result import (
    RelatedContentResult,
)


class FakeProjectDiscoveryRepository:
    def __init__(
        self,
        *,
        manual: list[RelatedContentResult] | None = None,
        candidates: list[DiscoveryCandidate] | None = None,
    ) -> None:
        self.manual = manual or []
        self.candidates = candidates or []
        self.loaded_similar = False

    async def get_manual_related_projects(self, project_id, *, limit: int):
        _ = project_id
        _ = limit
        return self.manual

    async def get_similar_project_candidates(self, project_id, *, limit: int):
        _ = project_id
        _ = limit
        self.loaded_similar = True
        return self.candidates


class FakeUnitOfWork:
    def __init__(self, session: object) -> None:
        self.session = session

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        return None


class FixedClock:
    def now(self) -> datetime:
        return datetime(2026, 6, 1, tzinfo=UTC)


@pytest.mark.asyncio
async def test_get_related_projects_returns_manual_relationships() -> None:
    project_id = uuid7()
    manual = RelatedContentResult(
        id=uuid7(),
        content_type=SearchContentType.PROJECT,
        title="Manual Project",
        slug="manual-project",
        score=999.0,
        cover_media_id=None,
    )
    repository = FakeProjectDiscoveryRepository(manual=[manual])
    use_case = GetRelatedProjectsUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
        clock=FixedClock(),
        performance_monitor=FakePerformanceMonitor(),
    )

    result = await use_case.execute(GetRelatedProjectsQuery(project_id=project_id))

    assert len(result.items) == 1
    assert result.items[0].title == "Manual Project"
    assert repository.loaded_similar is False


@pytest.mark.asyncio
async def test_get_related_projects_falls_back_to_similar_candidates() -> None:
    project_id = uuid7()
    candidate = DiscoveryCandidate(
        id=uuid7(),
        content_type=SearchContentType.PROJECT,
        title="Similar Project",
        slug="similar-project",
        cover_media_id=None,
        shared_technology_count=2,
        is_featured=False,
        updated_at=datetime(2026, 5, 1, tzinfo=UTC),
    )
    repository = FakeProjectDiscoveryRepository(candidates=[candidate])
    use_case = GetRelatedProjectsUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
        clock=FixedClock(),
        performance_monitor=FakePerformanceMonitor(),
    )

    result = await use_case.execute(GetRelatedProjectsQuery(project_id=project_id))

    assert repository.loaded_similar is True
    assert len(result.items) == 1
    assert result.items[0].title == "Similar Project"


def test_discovery_mapper_rejects_invalid_limit() -> None:
    with pytest.raises(InvalidSearchQueryError, match="limit"):
        DiscoveryApplicationMapper.normalize_limit(0)

    with pytest.raises(InvalidSearchQueryError, match="limit"):
        DiscoveryApplicationMapper.normalize_limit(11)
