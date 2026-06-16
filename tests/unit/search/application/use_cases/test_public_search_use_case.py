from datetime import UTC, datetime

import pytest

from core.uuid7 import uuid7
from modules.search.application.dto.search_results import SearchListResult, SearchResultDto
from modules.search.application.queries.public_search_queries import PublicSearchQuery
from modules.search.application.queries.search_queries import SearchContentQuery
from modules.search.application.use_cases.public_search_use_case import PublicSearchUseCase
from modules.search.domain.enums.search_content_type import SearchContentType


class FakeSearchContentUseCase:
    def __init__(self) -> None:
        self.last_query: SearchContentQuery | None = None

    async def execute(self, query: SearchContentQuery) -> SearchListResult:
        self.last_query = query
        return SearchListResult(
            items=[
                SearchResultDto(
                    id=uuid7(),
                    content_type=SearchContentType.PROJECT,
                    title="Portfolio Platform",
                    slug="portfolio-platform",
                    excerpt_or_summary="Summary",
                    rank=0.5,
                    is_featured=False,
                    published_at=datetime(2026, 1, 1, tzinfo=UTC),
                    cover_media_id=None,
                )
            ],
            page=query.page,
            page_size=query.page_size,
            total=1,
            pages=1,
        )


@pytest.mark.asyncio
async def test_public_search_delegates_to_search_content_use_case() -> None:
    search_content_use_case = FakeSearchContentUseCase()
    use_case = PublicSearchUseCase(search_content_use_case=search_content_use_case)

    result = await use_case.execute(
        PublicSearchQuery(
            query="portfolio",
            page=2,
            page_size=10,
            content_types=(SearchContentType.PROJECT, SearchContentType.BLOG),
            featured_only=True,
        )
    )

    assert search_content_use_case.last_query is not None
    assert search_content_use_case.last_query.query == "portfolio"
    assert search_content_use_case.last_query.page == 2
    assert search_content_use_case.last_query.page_size == 10
    assert search_content_use_case.last_query.content_types == (
        SearchContentType.PROJECT,
        SearchContentType.BLOG,
    )
    assert search_content_use_case.last_query.featured_only is True
    assert result.total == 1
    assert len(result.items) == 1
