from sqlalchemy import union_all
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PaginatedResult
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.search_result import SearchResult
from modules.search.domain.repositories.search_repositories import SearchRepository
from modules.search.domain.value_objects.search_criteria import SearchCriteria
from modules.search.infrastructure.repositories.search_query_support import (
    empty_search_page,
    execute_paginated_search,
)
from modules.search.infrastructure.repositories.search_statements import (
    build_ai_showcase_search_statement,
    build_architecture_search_statement,
    build_blog_search_statement,
    build_project_search_statement,
)


class SqlAlchemySearchRepository(SearchRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def search(self, criteria: SearchCriteria) -> PaginatedResult[SearchResult]:
        if not criteria.normalized_query:
            return empty_search_page(criteria)

        statements = []
        if criteria.includes_content_type(SearchContentType.PROJECT):
            statements.append(build_project_search_statement(criteria))
        if criteria.includes_content_type(SearchContentType.BLOG):
            statements.append(build_blog_search_statement(criteria))
        if criteria.includes_content_type(SearchContentType.ARCHITECTURE):
            statements.append(build_architecture_search_statement(criteria))
        if criteria.includes_content_type(SearchContentType.AI_SHOWCASE):
            statements.append(build_ai_showcase_search_statement(criteria))

        if not statements:
            return empty_search_page(criteria)

        union_statement = statements[0]
        for statement in statements[1:]:
            union_statement = union_all(union_statement, statement)

        return await execute_paginated_search(
            session=self._session,
            criteria=criteria,
            union_statement=union_statement,
        )
