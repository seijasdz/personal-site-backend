from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PaginatedResult
from modules.search.domain.read_models.search_result import SearchResult
from modules.search.domain.repositories.search_repositories import (
    ArchitectureSearchRepository,
)
from modules.search.domain.value_objects.search_criteria import SearchCriteria
from modules.search.infrastructure.repositories.search_query_support import (
    empty_search_page,
    execute_paginated_search,
)
from modules.search.infrastructure.repositories.search_statements import (
    build_architecture_search_statement,
)


class SqlAlchemyArchitectureSearchRepository(ArchitectureSearchRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def search(self, criteria: SearchCriteria) -> PaginatedResult[SearchResult]:
        if not criteria.normalized_query:
            return empty_search_page(criteria)

        return await execute_paginated_search(
            session=self._session,
            criteria=criteria,
            union_statement=build_architecture_search_statement(criteria),
        )
