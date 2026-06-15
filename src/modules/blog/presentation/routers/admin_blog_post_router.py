from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from modules.auth.presentation.models.current_user import CurrentUser
from modules.blog.application.queries.blog_post_queries import (
    GetBlogPostQuery,
    ListBlogPostsQuery,
)
from modules.blog.application.use_cases.archive_blog_post_use_case import (
    ArchiveBlogPostUseCase,
)
from modules.blog.application.use_cases.blog_post_query_use_cases import (
    GetBlogPostUseCase,
    ListBlogPostsUseCase,
)
from modules.blog.application.use_cases.create_blog_post_use_case import (
    CreateBlogPostUseCase,
)
from modules.blog.application.use_cases.delete_blog_post_use_case import (
    DeleteBlogPostUseCase,
)
from modules.blog.application.use_cases.publish_blog_post_use_case import (
    PublishBlogPostUseCase,
)
from modules.blog.application.use_cases.update_blog_post_use_case import (
    UpdateBlogPostUseCase,
)
from modules.blog.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.blog.presentation.dependencies.blog_dependencies import (
    get_archive_blog_post_use_case,
    get_create_blog_post_use_case,
    get_delete_blog_post_use_case,
    get_get_blog_post_use_case,
    get_list_blog_posts_use_case,
    get_publish_blog_post_use_case,
    get_update_blog_post_use_case,
)
from modules.blog.presentation.mappers.blog_presentation_mapper import (
    BlogPresentationMapper,
)
from modules.blog.presentation.requests.blog_post_requests import (
    CreateBlogPostRequest,
    UpdateBlogPostRequest,
)
from modules.blog.presentation.responses.blog_post_responses import (
    BlogPostListResponse,
    BlogPostResponse,
)

router = APIRouter(prefix="/admin/blog/posts", tags=["admin-blog-posts"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=BlogPostResponse,
)
async def create_blog_post(
    request: CreateBlogPostRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[CreateBlogPostUseCase, Depends(get_create_blog_post_use_case)],
) -> BlogPostResponse:
    result = await use_case.execute(
        BlogPresentationMapper.to_create_post_command(
            request,
            actor_id=current_user.id,
        )
    )
    return BlogPresentationMapper.to_post_response(result)


@router.get("", response_model=BlogPostListResponse)
async def list_blog_posts(
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[ListBlogPostsUseCase, Depends(get_list_blog_posts_use_case)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> BlogPostListResponse:
    _ = current_user
    result = await use_case.execute(ListBlogPostsQuery(page=page, page_size=page_size))
    return BlogPresentationMapper.to_post_list_response(result)


@router.get("/{blog_post_id}", response_model=BlogPostResponse)
async def get_blog_post(
    blog_post_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[GetBlogPostUseCase, Depends(get_get_blog_post_use_case)],
) -> BlogPostResponse:
    _ = current_user
    result = await use_case.execute(GetBlogPostQuery(blog_post_id=blog_post_id))
    return BlogPresentationMapper.to_post_response(result)


@router.patch("/{blog_post_id}", response_model=BlogPostResponse)
async def update_blog_post(
    blog_post_id: UUID,
    request: UpdateBlogPostRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[UpdateBlogPostUseCase, Depends(get_update_blog_post_use_case)],
) -> BlogPostResponse:
    result = await use_case.execute(
        BlogPresentationMapper.to_update_post_command(
            blog_post_id,
            request,
            actor_id=current_user.id,
        )
    )
    return BlogPresentationMapper.to_post_response(result)


@router.delete("/{blog_post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_blog_post(
    blog_post_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[DeleteBlogPostUseCase, Depends(get_delete_blog_post_use_case)],
) -> None:
    await use_case.execute(
        BlogPresentationMapper.to_delete_post_command(
            blog_post_id,
            actor_id=current_user.id,
        )
    )


@router.post("/{blog_post_id}/publish", response_model=BlogPostResponse)
async def publish_blog_post(
    blog_post_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        PublishBlogPostUseCase,
        Depends(get_publish_blog_post_use_case),
    ],
) -> BlogPostResponse:
    result = await use_case.execute(
        BlogPresentationMapper.to_publish_post_command(
            blog_post_id,
            actor_id=current_user.id,
        )
    )
    return BlogPresentationMapper.to_post_response(result)


@router.post("/{blog_post_id}/archive", response_model=BlogPostResponse)
async def archive_blog_post(
    blog_post_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        ArchiveBlogPostUseCase,
        Depends(get_archive_blog_post_use_case),
    ],
) -> BlogPostResponse:
    result = await use_case.execute(
        BlogPresentationMapper.to_archive_post_command(
            blog_post_id,
            actor_id=current_user.id,
        )
    )
    return BlogPresentationMapper.to_post_response(result)
