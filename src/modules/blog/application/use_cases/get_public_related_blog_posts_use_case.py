from __future__ import annotations

from modules.blog.application.queries.public_blog_post_queries import (
    GetPublicBlogPostBySlugQuery,
    GetPublicRelatedBlogPostsQuery,
)
from modules.blog.application.use_cases.public_blog_post_use_cases import (
    GetPublicBlogPostBySlugUseCase,
)
from modules.search.application.dto.discovery_results import RelatedContentListResult
from modules.search.application.mappers.discovery_application_mapper import (
    DiscoveryApplicationMapper,
)
from modules.search.application.queries.discovery_queries import GetRelatedBlogPostsQuery
from modules.search.application.use_cases.get_related_blog_posts_use_case import (
    GetRelatedBlogPostsUseCase,
)


class GetPublicRelatedBlogPostsUseCase:
    def __init__(
        self,
        *,
        get_public_blog_post_by_slug_use_case: GetPublicBlogPostBySlugUseCase,
        get_related_blog_posts_use_case: GetRelatedBlogPostsUseCase,
    ) -> None:
        self._get_public_blog_post_by_slug_use_case = (
            get_public_blog_post_by_slug_use_case
        )
        self._get_related_blog_posts_use_case = get_related_blog_posts_use_case

    async def execute(
        self,
        query: GetPublicRelatedBlogPostsQuery,
    ) -> RelatedContentListResult:
        post = await self._get_public_blog_post_by_slug_use_case.execute(
            GetPublicBlogPostBySlugQuery(slug=query.slug)
        )
        limit = DiscoveryApplicationMapper.resolve_limit(query.limit)
        return await self._get_related_blog_posts_use_case.execute(
            GetRelatedBlogPostsQuery(blog_post_id=post.id, limit=limit)
        )
