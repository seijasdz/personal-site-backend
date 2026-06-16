from datetime import datetime

import pytest
from tests.helpers.observability import FakePerformanceMonitor

from core.database.pagination import PaginatedResult
from core.security.clock import Clock
from modules.search.application.exceptions.search_application_errors import (
    InvalidSearchQueryError,
)
from modules.search.application.mappers.search_application_mapper import (
    SearchApplicationMapper,
)
from modules.search.application.queries.search_queries import (
    SearchAiShowcaseQuery,
    SearchArchitectureQuery,
    SearchBlogQuery,
    SearchContentQuery,
    SearchProjectsQuery,
)
from modules.search.application.use_cases.search_ai_showcase_use_case import (
    SearchAiShowcaseUseCase,
)
from modules.search.application.use_cases.search_architecture_use_case import (
    SearchArchitectureUseCase,
)
from modules.search.application.use_cases.search_blog_use_case import (
    SearchBlogUseCase,
)
from modules.search.application.use_cases.search_content_use_case import (
    SearchContentUseCase,
)
from modules.search.application.use_cases.search_projects_use_case import (
    SearchProjectsUseCase,
)
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.search_result import SearchResult
from modules.search.domain.value_objects.search_criteria import SearchCriteria


class FixedClock(Clock):
    def __init__(self, fixed_time: datetime) -> None:
        self._fixed_time = fixed_time

    def now(self) -> datetime:
        return self._fixed_time


class FakeSearchRepository:
    def __init__(self, *, results: PaginatedResult[SearchResult] | None = None) -> None:
        self.last_criteria: SearchCriteria | None = None
        self._results = results or PaginatedResult(
            items=[],
            page=1,
            page_size=20,
            total=0,
        )

    async def search(self, criteria: SearchCriteria) -> PaginatedResult[SearchResult]:
        self.last_criteria = criteria
        return self._results


class FakeUnitOfWork:
    def __init__(self, session: object) -> None:
        self.session = session

    async def __aenter__(self) -> "FakeUnitOfWork":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        return None

    async def commit(self) -> None:
        return None


@pytest.mark.asyncio
async def test_search_content_use_case_returns_empty_results() -> None:
    repository = FakeSearchRepository()
    use_case = SearchContentUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
        performance_monitor=FakePerformanceMonitor(),
    )

    result = await use_case.execute(SearchContentQuery(query="   "))

    assert result.items == []
    assert result.total == 0


@pytest.mark.asyncio
async def test_search_projects_use_case_applies_featured_filter() -> None:
    repository = FakeSearchRepository()
    use_case = SearchProjectsUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
    )

    await use_case.execute(
        SearchProjectsQuery(query="portfolio", page=2, page_size=10, featured_only=True)
    )

    assert repository.last_criteria is not None
    assert repository.last_criteria.featured_only is True
    assert repository.last_criteria.content_types == frozenset({SearchContentType.PROJECT})
    assert repository.last_criteria.page_request.page == 2


@pytest.mark.asyncio
async def test_search_content_use_case_applies_content_type_filter() -> None:
    repository = FakeSearchRepository()
    use_case = SearchContentUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
        performance_monitor=FakePerformanceMonitor(),
    )

    await use_case.execute(
        SearchContentQuery(
            query="platform",
            content_types=(SearchContentType.PROJECT, SearchContentType.BLOG),
        )
    )

    assert repository.last_criteria is not None
    assert repository.last_criteria.content_types == frozenset(
        {SearchContentType.PROJECT, SearchContentType.BLOG}
    )


@pytest.mark.asyncio
async def test_search_blog_use_case_delegates_to_repository() -> None:
    repository = FakeSearchRepository()
    use_case = SearchBlogUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
    )

    await use_case.execute(SearchBlogQuery(query="backend"))

    assert repository.last_criteria is not None
    assert repository.last_criteria.content_types == frozenset({SearchContentType.BLOG})


@pytest.mark.asyncio
async def test_search_architecture_use_case_delegates_to_repository() -> None:
    repository = FakeSearchRepository()
    use_case = SearchArchitectureUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
    )

    await use_case.execute(SearchArchitectureQuery(query="modular"))

    assert repository.last_criteria is not None
    assert repository.last_criteria.content_types == frozenset(
        {SearchContentType.ARCHITECTURE}
    )


@pytest.mark.asyncio
async def test_search_ai_showcase_use_case_delegates_to_repository() -> None:
    repository = FakeSearchRepository()
    use_case = SearchAiShowcaseUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
    )

    await use_case.execute(SearchAiShowcaseQuery(query="agents"))

    assert repository.last_criteria is not None
    assert repository.last_criteria.content_types == frozenset(
        {SearchContentType.AI_SHOWCASE}
    )


def test_search_mapper_rejects_invalid_page_size() -> None:
    with pytest.raises(InvalidSearchQueryError, match="page_size"):
        SearchApplicationMapper.to_criteria_from_content_query(
            SearchContentQuery(query="test", page=1, page_size=0)
        )


def test_search_mapper_rejects_empty_content_types_tuple() -> None:
    with pytest.raises(InvalidSearchQueryError, match="content_types"):
        SearchApplicationMapper.to_criteria_from_content_query(
            SearchContentQuery(query="test", content_types=())
        )
