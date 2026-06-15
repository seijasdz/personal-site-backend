from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.blog.application.dto.blog_tag_results import (
    BlogTagListResult,
    BlogTagResult,
)
from modules.blog.application.exceptions.blog_application_errors import (
    BlogTagNotFoundError,
)
from modules.blog.application.mappers.blog_application_mapper import (
    BlogApplicationMapper,
)
from modules.blog.application.queries.blog_tag_queries import (
    GetBlogTagQuery,
    ListBlogTagsQuery,
)
from modules.blog.domain.repositories.blog_tag_repository import BlogTagRepository

RepositoryFactory = Callable[[object], BlogTagRepository]


class GetBlogTagUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetBlogTagQuery) -> BlogTagResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            tag = await repository.get_by_id(query.tag_id)
            if tag is None:
                raise BlogTagNotFoundError(
                    f"Blog tag not found: {query.tag_id!r}."
                )
            return BlogApplicationMapper.to_blog_tag_result(tag)


class ListBlogTagsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: ListBlogTagsQuery) -> BlogTagListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_tags(page_request)
            return BlogApplicationMapper.to_tag_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )
