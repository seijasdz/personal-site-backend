from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.blog.application.dto.public_blog_post_results import (
    PublicBlogPostListResult,
    PublicBlogPostResult,
)
from modules.blog.application.exceptions.blog_application_errors import (
    BlogPostNotFoundError,
)
from modules.blog.application.mappers.public_blog_post_application_mapper import (
    PublicBlogPostApplicationMapper,
)
from modules.blog.application.queries.public_blog_post_queries import (
    GetPublicBlogPostBySlugQuery,
    ListPublicBlogPostsQuery,
)
from modules.blog.domain.repositories.public_blog_post_read_repository import (
    PublicBlogPostReadRepository,
)

RepositoryFactory = Callable[[object], PublicBlogPostReadRepository]


class ListPublicBlogPostsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(
        self,
        query: ListPublicBlogPostsQuery,
    ) -> PublicBlogPostListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        filters = PublicBlogPostApplicationMapper.to_list_filters(
            featured=query.featured,
            category=query.category,
            tag=query.tag,
        )
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_published(page_request, filters)
            return PublicBlogPostApplicationMapper.to_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )


class GetPublicBlogPostBySlugUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(
        self,
        query: GetPublicBlogPostBySlugQuery,
    ) -> PublicBlogPostResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            post = await repository.get_published_by_slug(query.slug)
            if post is None:
                raise BlogPostNotFoundError(
                    f"Blog post not found: {query.slug!r}."
                )
            return PublicBlogPostApplicationMapper.to_detail_result(post)
