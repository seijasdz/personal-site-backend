from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from modules.auth.presentation.models.current_user import CurrentUser
from modules.blog.application.queries.blog_tag_queries import (
    GetBlogTagQuery,
    ListBlogTagsQuery,
)
from modules.blog.application.use_cases.blog_tag_query_use_cases import (
    GetBlogTagUseCase,
    ListBlogTagsUseCase,
)
from modules.blog.application.use_cases.create_blog_tag_use_case import (
    CreateBlogTagUseCase,
)
from modules.blog.application.use_cases.delete_blog_tag_use_case import (
    DeleteBlogTagUseCase,
)
from modules.blog.application.use_cases.update_blog_tag_use_case import (
    UpdateBlogTagUseCase,
)
from modules.blog.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.blog.presentation.dependencies.blog_dependencies import (
    get_create_blog_tag_use_case,
    get_delete_blog_tag_use_case,
    get_get_blog_tag_use_case,
    get_list_blog_tags_use_case,
    get_update_blog_tag_use_case,
)
from modules.blog.presentation.mappers.blog_presentation_mapper import (
    BlogPresentationMapper,
)
from modules.blog.presentation.requests.blog_tag_requests import (
    CreateBlogTagRequest,
    UpdateBlogTagRequest,
)
from modules.blog.presentation.responses.blog_tag_responses import (
    BlogTagListResponse,
    BlogTagResponse,
)

router = APIRouter(prefix="/admin/blog/tags", tags=["admin-blog-tags"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=BlogTagResponse,
)
async def create_blog_tag(
    request: CreateBlogTagRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[CreateBlogTagUseCase, Depends(get_create_blog_tag_use_case)],
) -> BlogTagResponse:
    result = await use_case.execute(
        BlogPresentationMapper.to_create_tag_command(
            request,
            actor_id=current_user.id,
        )
    )
    return BlogPresentationMapper.to_tag_response(result)


@router.get("", response_model=BlogTagListResponse)
async def list_blog_tags(
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[ListBlogTagsUseCase, Depends(get_list_blog_tags_use_case)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> BlogTagListResponse:
    _ = current_user
    result = await use_case.execute(ListBlogTagsQuery(page=page, page_size=page_size))
    return BlogPresentationMapper.to_tag_list_response(result)


@router.get("/{tag_id}", response_model=BlogTagResponse)
async def get_blog_tag(
    tag_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[GetBlogTagUseCase, Depends(get_get_blog_tag_use_case)],
) -> BlogTagResponse:
    _ = current_user
    result = await use_case.execute(GetBlogTagQuery(tag_id=tag_id))
    return BlogPresentationMapper.to_tag_response(result)


@router.patch("/{tag_id}", response_model=BlogTagResponse)
async def update_blog_tag(
    tag_id: UUID,
    request: UpdateBlogTagRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[UpdateBlogTagUseCase, Depends(get_update_blog_tag_use_case)],
) -> BlogTagResponse:
    result = await use_case.execute(
        BlogPresentationMapper.to_update_tag_command(
            tag_id,
            request,
            actor_id=current_user.id,
        )
    )
    return BlogPresentationMapper.to_tag_response(result)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_blog_tag(
    tag_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[DeleteBlogTagUseCase, Depends(get_delete_blog_tag_use_case)],
) -> None:
    await use_case.execute(
        BlogPresentationMapper.to_delete_tag_command(
            tag_id,
            actor_id=current_user.id,
        )
    )
