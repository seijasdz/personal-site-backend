from modules.search.application.dto.search_results import SearchListResult
from modules.search.application.queries.public_search_queries import PublicSearchQuery
from modules.search.application.queries.search_queries import SearchContentQuery
from modules.search.application.use_cases.search_content_use_case import (
    SearchContentUseCase,
)


class PublicSearchUseCase:
    def __init__(self, *, search_content_use_case: SearchContentUseCase) -> None:
        self._search_content_use_case = search_content_use_case

    async def execute(self, query: PublicSearchQuery) -> SearchListResult:
        return await self._search_content_use_case.execute(
            SearchContentQuery(
                query=query.query,
                page=query.page,
                page_size=query.page_size,
                content_types=query.content_types,
                featured_only=query.featured_only,
            )
        )
