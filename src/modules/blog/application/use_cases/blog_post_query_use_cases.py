from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.blog.application.dto.blog_post_results import (
    BlogPostListResult,
    BlogPostResult,
)
from modules.blog.application.exceptions.blog_application_errors import (
    BlogPostNotFoundError,
)
from modules.blog.application.mappers.blog_application_mapper import (
    BlogApplicationMapper,
)
from modules.blog.application.queries.blog_post_queries import (
    GetBlogPostBySlugQuery,
    GetBlogPostQuery,
    ListBlogPostsQuery,
)
from modules.blog.domain.repositories.blog_post_repository import BlogPostRepository

RepositoryFactory = Callable[[object], BlogPostRepository]


class GetBlogPostUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetBlogPostQuery) -> BlogPostResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            blog_post = await repository.get_by_id(query.blog_post_id)
            if blog_post is None:
                raise BlogPostNotFoundError(
                    f"Blog post not found: {query.blog_post_id!r}."
                )
            return BlogApplicationMapper.to_blog_post_result(blog_post)


class GetBlogPostBySlugUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetBlogPostBySlugQuery) -> BlogPostResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            blog_post = await repository.get_by_slug(query.slug)
            if blog_post is None:
                raise BlogPostNotFoundError(
                    f"Blog post not found: {query.slug!r}."
                )
            return BlogApplicationMapper.to_blog_post_result(blog_post)


class ListBlogPostsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: ListBlogPostsQuery) -> BlogPostListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_blog_posts(page_request)
            return BlogApplicationMapper.to_post_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )
