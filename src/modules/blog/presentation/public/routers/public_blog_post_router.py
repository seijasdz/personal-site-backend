from typing import Annotated

from fastapi import APIRouter, Depends, Query

from modules.blog.application.queries.public_blog_post_queries import (
    GetPublicBlogPostBySlugQuery,
    GetPublicRelatedBlogPostsQuery,
    ListPublicBlogPostsQuery,
)
from modules.blog.application.use_cases.get_public_related_blog_posts_use_case import (
    GetPublicRelatedBlogPostsUseCase,
)
from modules.blog.application.use_cases.public_blog_post_use_cases import (
    GetPublicBlogPostBySlugUseCase,
    ListPublicBlogPostsUseCase,
)
from modules.blog.presentation.public.dependencies.public_blog_post_dependencies import (  # noqa: E501
    get_get_public_blog_post_by_slug_use_case,
    get_get_public_related_blog_posts_use_case,
    get_list_public_blog_posts_use_case,
)
from modules.blog.presentation.public.mappers.public_blog_post_presentation_mapper import (  # noqa: E501
    PublicBlogPostPresentationMapper,
)
from modules.blog.presentation.public.responses.public_blog_post_responses import (
    PublicBlogPostListResponse,
    PublicBlogPostResponse,
)
from modules.search.presentation.public.responses.public_related_content_responses import (  # noqa: E501
    PublicRelatedContentListResponse,
)

router = APIRouter(prefix="/public/blog", tags=["public-blog"])


@router.get("", response_model=PublicBlogPostListResponse)
async def list_public_blog_posts(
    use_case: Annotated[
        ListPublicBlogPostsUseCase,
        Depends(get_list_public_blog_posts_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    featured: Annotated[bool | None, Query()] = None,
    category: Annotated[str | None, Query()] = None,
    tag: Annotated[str | None, Query()] = None,
) -> PublicBlogPostListResponse:
    result = await use_case.execute(
        ListPublicBlogPostsQuery(
            page=page,
            page_size=page_size,
            featured=featured,
            category=category,
            tag=tag,
        )
    )
    return PublicBlogPostPresentationMapper.to_list_response(result)


@router.get("/{slug}/related", response_model=PublicRelatedContentListResponse)
async def get_public_related_blog_posts(
    slug: str,
    use_case: Annotated[
        GetPublicRelatedBlogPostsUseCase,
        Depends(get_get_public_related_blog_posts_use_case),
    ],
    limit: Annotated[int, Query(ge=1, le=10)] = 5,
) -> PublicRelatedContentListResponse:
    result = await use_case.execute(
        GetPublicRelatedBlogPostsQuery(slug=slug, limit=limit)
    )
    return PublicBlogPostPresentationMapper.to_related_content_response(result)


@router.get("/{slug}", response_model=PublicBlogPostResponse)
async def get_public_blog_post_by_slug(
    slug: str,
    use_case: Annotated[
        GetPublicBlogPostBySlugUseCase,
        Depends(get_get_public_blog_post_by_slug_use_case),
    ],
) -> PublicBlogPostResponse:
    result = await use_case.execute(GetPublicBlogPostBySlugQuery(slug=slug))
    return PublicBlogPostPresentationMapper.to_post_response(result)
