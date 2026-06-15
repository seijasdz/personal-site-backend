from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.blog.application.dto.blog_category_results import (
    BlogCategoryListResult,
    BlogCategoryResult,
)
from modules.blog.application.exceptions.blog_application_errors import (
    BlogCategoryNotFoundError,
)
from modules.blog.application.mappers.blog_application_mapper import (
    BlogApplicationMapper,
)
from modules.blog.application.queries.blog_category_queries import (
    GetBlogCategoryQuery,
    ListBlogCategoriesQuery,
)
from modules.blog.domain.repositories.blog_category_repository import (
    BlogCategoryRepository,
)

RepositoryFactory = Callable[[object], BlogCategoryRepository]


class GetBlogCategoryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetBlogCategoryQuery) -> BlogCategoryResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            category = await repository.get_by_id(query.category_id)
            if category is None:
                raise BlogCategoryNotFoundError(
                    f"Blog category not found: {query.category_id!r}."
                )
            return BlogApplicationMapper.to_blog_category_result(category)


class ListBlogCategoriesUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: ListBlogCategoriesQuery) -> BlogCategoryListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_categories(page_request)
            return BlogApplicationMapper.to_category_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )
