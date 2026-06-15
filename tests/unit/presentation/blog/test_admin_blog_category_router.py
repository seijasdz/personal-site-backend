from datetime import UTC, datetime

from tests.unit.presentation.blog.conftest import (
    FakeCreateBlogCategoryUseCase,
    FakeDeleteBlogCategoryUseCase,
    FakeGetBlogCategoryUseCase,
    FakeListBlogCategoriesUseCase,
)

from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.blog.application.commands.blog_category_commands import (
    CreateBlogCategoryCommand,
)
from modules.blog.application.dto.blog_category_results import (
    BlogCategoryListItemResult,
    BlogCategoryListResult,
    BlogCategoryResult,
)
from modules.blog.application.exceptions.blog_application_errors import (
    BlogCategoryNotFoundError,
)
from modules.blog.application.queries.blog_category_queries import (
    GetBlogCategoryQuery,
    ListBlogCategoriesQuery,
)
from modules.blog.domain.exceptions.blog_errors import DuplicateBlogCategorySlugError
from modules.blog.presentation.dependencies.authorization import require_content_access
from modules.blog.presentation.dependencies.blog_dependencies import (
    get_create_blog_category_use_case,
    get_delete_blog_category_use_case,
    get_get_blog_category_use_case,
    get_list_blog_categories_use_case,
)


def test_admin_blog_category_routes_are_registered(
    authenticated_blog_client,
) -> None:
    paths = authenticated_blog_client.app.openapi()["paths"]

    assert "/api/v1/admin/blog/categories" in paths
    assert "/api/v1/admin/blog/categories/{category_id}" in paths


def test_create_blog_category_returns_created_response(
    authenticated_blog_app,
    authenticated_blog_client,
    current_user,
) -> None:
    category_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateBlogCategoryUseCase()

    async def execute(command: CreateBlogCategoryCommand) -> BlogCategoryResult:
        assert command.name == "Engineering"
        assert command.actor_id == current_user.id
        return BlogCategoryResult(
            category_id=category_id,
            name="Engineering",
            slug="engineering",
            description="Engineering posts.",
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_create_blog_category_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.post(
        "/api/v1/admin/blog/categories",
        json={
            "name": "Engineering",
            "slug": "engineering",
            "description": "Engineering posts.",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json()["slug"] == "engineering"


def test_get_blog_category_returns_not_found(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeGetBlogCategoryUseCase()

    async def execute(query: GetBlogCategoryQuery) -> BlogCategoryResult:
        raise BlogCategoryNotFoundError(f"Blog category not found: {query.category_id!r}.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_get_blog_category_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.get(
        f"/api/v1/admin/blog/categories/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_list_blog_categories_returns_paginated_response(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeListBlogCategoriesUseCase()

    async def execute(query: ListBlogCategoriesQuery) -> BlogCategoryListResult:
        assert query.page == 1
        return BlogCategoryListResult(
            items=[
                BlogCategoryListItemResult(
                    category_id=uuid7(),
                    name="Engineering",
                    slug="engineering",
                    created_at=datetime(2026, 1, 1, tzinfo=UTC),
                    updated_at=datetime(2026, 1, 1, tzinfo=UTC),
                )
            ],
            page=1,
            page_size=20,
            total=1,
            pages=1,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_list_blog_categories_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.get(
        "/api/v1/admin/blog/categories",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_create_blog_category_returns_duplicate_slug_conflict(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeCreateBlogCategoryUseCase()

    async def execute(command: CreateBlogCategoryCommand) -> BlogCategoryResult:
        raise DuplicateBlogCategorySlugError("duplicate slug")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_create_blog_category_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.post(
        "/api/v1/admin/blog/categories",
        json={"name": "Engineering", "slug": "engineering"},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_blog_category_routes_require_authentication(blog_client) -> None:
    response = blog_client.get("/api/v1/admin/blog/categories")
    assert response.status_code == 401


def test_blog_category_routes_reject_unauthorized_role(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError("denied")

    authenticated_blog_app.dependency_overrides[require_content_access] = deny_access

    response = authenticated_blog_client.get(
        "/api/v1/admin/blog/categories",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_create_blog_category_returns_422_for_empty_name(
    authenticated_blog_client,
) -> None:
    response = authenticated_blog_client.post(
        "/api/v1/admin/blog/categories",
        json={"name": ""},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_delete_blog_category_returns_no_content(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeDeleteBlogCategoryUseCase()

    async def execute(command) -> None:
        return None

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_delete_blog_category_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.delete(
        f"/api/v1/admin/blog/categories/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 204
