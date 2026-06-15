from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from modules.auth.presentation.models.current_user import CurrentUser
from modules.blog.application.queries.blog_category_queries import (
    GetBlogCategoryQuery,
    ListBlogCategoriesQuery,
)
from modules.blog.application.use_cases.blog_category_query_use_cases import (
    GetBlogCategoryUseCase,
    ListBlogCategoriesUseCase,
)
from modules.blog.application.use_cases.create_blog_category_use_case import (
    CreateBlogCategoryUseCase,
)
from modules.blog.application.use_cases.delete_blog_category_use_case import (
    DeleteBlogCategoryUseCase,
)
from modules.blog.application.use_cases.update_blog_category_use_case import (
    UpdateBlogCategoryUseCase,
)
from modules.blog.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.blog.presentation.dependencies.blog_dependencies import (
    get_create_blog_category_use_case,
    get_delete_blog_category_use_case,
    get_get_blog_category_use_case,
    get_list_blog_categories_use_case,
    get_update_blog_category_use_case,
)
from modules.blog.presentation.mappers.blog_presentation_mapper import (
    BlogPresentationMapper,
)
from modules.blog.presentation.requests.blog_category_requests import (
    CreateBlogCategoryRequest,
    UpdateBlogCategoryRequest,
)
from modules.blog.presentation.responses.blog_category_responses import (
    BlogCategoryListResponse,
    BlogCategoryResponse,
)

router = APIRouter(prefix="/admin/blog/categories", tags=["admin-blog-categories"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=BlogCategoryResponse,
)
async def create_blog_category(
    request: CreateBlogCategoryRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        CreateBlogCategoryUseCase,
        Depends(get_create_blog_category_use_case),
    ],
) -> BlogCategoryResponse:
    result = await use_case.execute(
        BlogPresentationMapper.to_create_category_command(
            request,
            actor_id=current_user.id,
        )
    )
    return BlogPresentationMapper.to_category_response(result)


@router.get("", response_model=BlogCategoryListResponse)
async def list_blog_categories(
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        ListBlogCategoriesUseCase,
        Depends(get_list_blog_categories_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> BlogCategoryListResponse:
    _ = current_user
    result = await use_case.execute(
        ListBlogCategoriesQuery(page=page, page_size=page_size)
    )
    return BlogPresentationMapper.to_category_list_response(result)


@router.get("/{category_id}", response_model=BlogCategoryResponse)
async def get_blog_category(
    category_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        GetBlogCategoryUseCase,
        Depends(get_get_blog_category_use_case),
    ],
) -> BlogCategoryResponse:
    _ = current_user
    result = await use_case.execute(GetBlogCategoryQuery(category_id=category_id))
    return BlogPresentationMapper.to_category_response(result)


@router.patch("/{category_id}", response_model=BlogCategoryResponse)
async def update_blog_category(
    category_id: UUID,
    request: UpdateBlogCategoryRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        UpdateBlogCategoryUseCase,
        Depends(get_update_blog_category_use_case),
    ],
) -> BlogCategoryResponse:
    result = await use_case.execute(
        BlogPresentationMapper.to_update_category_command(
            category_id,
            request,
            actor_id=current_user.id,
        )
    )
    return BlogPresentationMapper.to_category_response(result)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_blog_category(
    category_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        DeleteBlogCategoryUseCase,
        Depends(get_delete_blog_category_use_case),
    ],
) -> None:
    await use_case.execute(
        BlogPresentationMapper.to_delete_category_command(
            category_id,
            actor_id=current_user.id,
        )
    )
