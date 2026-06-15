from datetime import UTC, datetime

from tests.unit.presentation.blog.conftest import (
    FakeCreateBlogTagUseCase,
    FakeDeleteBlogTagUseCase,
    FakeGetBlogTagUseCase,
    FakeListBlogTagsUseCase,
)

from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.blog.application.commands.blog_tag_commands import CreateBlogTagCommand
from modules.blog.application.dto.blog_tag_results import (
    BlogTagListItemResult,
    BlogTagListResult,
    BlogTagResult,
)
from modules.blog.application.exceptions.blog_application_errors import (
    BlogTagNotFoundError,
)
from modules.blog.application.queries.blog_tag_queries import (
    GetBlogTagQuery,
    ListBlogTagsQuery,
)
from modules.blog.domain.exceptions.blog_errors import DuplicateBlogTagSlugError
from modules.blog.presentation.dependencies.authorization import require_content_access
from modules.blog.presentation.dependencies.blog_dependencies import (
    get_create_blog_tag_use_case,
    get_delete_blog_tag_use_case,
    get_get_blog_tag_use_case,
    get_list_blog_tags_use_case,
)


def test_admin_blog_tag_routes_are_registered(authenticated_blog_client) -> None:
    paths = authenticated_blog_client.app.openapi()["paths"]

    assert "/api/v1/admin/blog/tags" in paths
    assert "/api/v1/admin/blog/tags/{tag_id}" in paths


def test_create_blog_tag_returns_created_response(
    authenticated_blog_app,
    authenticated_blog_client,
    current_user,
) -> None:
    tag_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateBlogTagUseCase()

    async def execute(command: CreateBlogTagCommand) -> BlogTagResult:
        assert command.name == "Python"
        assert command.actor_id == current_user.id
        return BlogTagResult(
            tag_id=tag_id,
            name="Python",
            slug="python",
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_create_blog_tag_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.post(
        "/api/v1/admin/blog/tags",
        json={"name": "Python", "slug": "python"},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json()["slug"] == "python"


def test_get_blog_tag_returns_not_found(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeGetBlogTagUseCase()

    async def execute(query: GetBlogTagQuery) -> BlogTagResult:
        raise BlogTagNotFoundError(f"Blog tag not found: {query.tag_id!r}.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_get_blog_tag_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.get(
        f"/api/v1/admin/blog/tags/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_list_blog_tags_returns_paginated_response(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeListBlogTagsUseCase()

    async def execute(query: ListBlogTagsQuery) -> BlogTagListResult:
        assert query.page == 1
        return BlogTagListResult(
            items=[
                BlogTagListItemResult(
                    tag_id=uuid7(),
                    name="Python",
                    slug="python",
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
    authenticated_blog_app.dependency_overrides[get_list_blog_tags_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.get(
        "/api/v1/admin/blog/tags",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_create_blog_tag_returns_duplicate_slug_conflict(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeCreateBlogTagUseCase()

    async def execute(command: CreateBlogTagCommand) -> BlogTagResult:
        raise DuplicateBlogTagSlugError("duplicate slug")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_create_blog_tag_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.post(
        "/api/v1/admin/blog/tags",
        json={"name": "Python", "slug": "python"},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_blog_tag_routes_require_authentication(blog_client) -> None:
    response = blog_client.get("/api/v1/admin/blog/tags")
    assert response.status_code == 401


def test_blog_tag_routes_reject_unauthorized_role(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError("denied")

    authenticated_blog_app.dependency_overrides[require_content_access] = deny_access

    response = authenticated_blog_client.get(
        "/api/v1/admin/blog/tags",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_create_blog_tag_returns_422_for_empty_name(
    authenticated_blog_client,
) -> None:
    response = authenticated_blog_client.post(
        "/api/v1/admin/blog/tags",
        json={"name": ""},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_delete_blog_tag_returns_no_content(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeDeleteBlogTagUseCase()

    async def execute(command) -> None:
        return None

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_delete_blog_tag_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.delete(
        f"/api/v1/admin/blog/tags/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 204
