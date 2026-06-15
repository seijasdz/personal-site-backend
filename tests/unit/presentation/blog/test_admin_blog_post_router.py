from datetime import UTC, datetime
from uuid import uuid4

from tests.unit.presentation.blog.conftest import (
    FakeArchiveBlogPostUseCase,
    FakeCreateBlogPostUseCase,
    FakeDeleteBlogPostUseCase,
    FakeGetBlogPostUseCase,
    FakeListBlogPostsUseCase,
    FakePublishBlogPostUseCase,
)

from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.blog.application.commands.blog_post_commands import CreateBlogPostCommand
from modules.blog.application.dto.blog_post_results import (
    BlogPostListItemResult,
    BlogPostListResult,
    BlogPostResult,
)
from modules.blog.application.exceptions.blog_application_errors import (
    BlogPostNotFoundError,
)
from modules.blog.application.queries.blog_post_queries import (
    GetBlogPostQuery,
    ListBlogPostsQuery,
)
from modules.blog.domain.exceptions.blog_errors import DuplicateBlogPostSlugError
from modules.blog.presentation.dependencies.authorization import require_content_access
from modules.blog.presentation.dependencies.blog_dependencies import (
    get_archive_blog_post_use_case,
    get_create_blog_post_use_case,
    get_delete_blog_post_use_case,
    get_get_blog_post_use_case,
    get_list_blog_posts_use_case,
    get_publish_blog_post_use_case,
)
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


def test_admin_blog_post_routes_are_registered(authenticated_blog_client) -> None:
    paths = authenticated_blog_client.app.openapi()["paths"]

    assert "/api/v1/admin/blog/posts" in paths
    assert "/api/v1/admin/blog/posts/{blog_post_id}" in paths
    assert "/api/v1/admin/blog/posts/{blog_post_id}/publish" in paths
    assert "/api/v1/admin/blog/posts/{blog_post_id}/archive" in paths


def test_create_blog_post_returns_created_response(
    authenticated_blog_app,
    authenticated_blog_client,
    current_user,
) -> None:
    blog_post_id = uuid7()
    category_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateBlogPostUseCase()

    async def execute(command: CreateBlogPostCommand) -> BlogPostResult:
        assert command.title == "Building APIs"
        assert command.category_id == category_id
        assert command.actor_id == current_user.id
        return BlogPostResult(
            blog_post_id=blog_post_id,
            title="Building APIs",
            slug="building-apis",
            excerpt="Excerpt",
            content="Content",
            reading_time=3,
            publication_status=PublicationStatus.DRAFT,
            is_featured=False,
            publish_at=None,
            seo_meta=SeoMeta(),
            cover_media_id=None,
            category_id=category_id,
            tags=[],
            technologies=[],
            related_posts=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_create_blog_post_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.post(
        "/api/v1/admin/blog/posts",
        json={
            "title": "Building APIs",
            "excerpt": "Excerpt",
            "content": "Content",
            "category_id": str(category_id),
            "slug": "building-apis",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json()["blog_post_id"] == str(blog_post_id)


def test_get_blog_post_returns_not_found(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeGetBlogPostUseCase()

    async def execute(query: GetBlogPostQuery) -> BlogPostResult:
        raise BlogPostNotFoundError(f"Blog post not found: {query.blog_post_id!r}.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_get_blog_post_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.get(
        f"/api/v1/admin/blog/posts/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_publish_blog_post_returns_ok(
    authenticated_blog_app,
    authenticated_blog_client,
    current_user,
) -> None:
    blog_post_id = uuid7()
    category_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakePublishBlogPostUseCase()

    async def execute(command) -> BlogPostResult:
        return BlogPostResult(
            blog_post_id=blog_post_id,
            title="Building APIs",
            slug="building-apis",
            excerpt="Excerpt",
            content="Content",
            reading_time=3,
            publication_status=PublicationStatus.PUBLISHED,
            is_featured=False,
            publish_at=None,
            seo_meta=SeoMeta(),
            cover_media_id=None,
            category_id=category_id,
            tags=[],
            technologies=[],
            related_posts=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_publish_blog_post_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.post(
        f"/api/v1/admin/blog/posts/{blog_post_id}/publish",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["publication_status"] == "published"


def test_archive_blog_post_returns_ok(
    authenticated_blog_app,
    authenticated_blog_client,
    current_user,
) -> None:
    blog_post_id = uuid7()
    category_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeArchiveBlogPostUseCase()

    async def execute(command) -> BlogPostResult:
        return BlogPostResult(
            blog_post_id=blog_post_id,
            title="Building APIs",
            slug="building-apis",
            excerpt="Excerpt",
            content="Content",
            reading_time=3,
            publication_status=PublicationStatus.ARCHIVED,
            is_featured=False,
            publish_at=None,
            seo_meta=SeoMeta(),
            cover_media_id=None,
            category_id=category_id,
            tags=[],
            technologies=[],
            related_posts=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_archive_blog_post_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.post(
        f"/api/v1/admin/blog/posts/{blog_post_id}/archive",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["publication_status"] == "archived"


def test_delete_blog_post_returns_no_content(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeDeleteBlogPostUseCase()

    async def execute(command) -> None:
        return None

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_delete_blog_post_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.delete(
        f"/api/v1/admin/blog/posts/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 204


def test_list_blog_posts_returns_paginated_response(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeListBlogPostsUseCase()

    async def execute(query: ListBlogPostsQuery) -> BlogPostListResult:
        assert query.page == 1
        return BlogPostListResult(
            items=[
                BlogPostListItemResult(
                    blog_post_id=uuid7(),
                    title="Building APIs",
                    slug="building-apis",
                    excerpt="Excerpt",
                    reading_time=3,
                    publication_status=PublicationStatus.DRAFT,
                    is_featured=False,
                    category_id=uuid4(),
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
    authenticated_blog_app.dependency_overrides[get_list_blog_posts_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.get(
        "/api/v1/admin/blog/posts",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_create_blog_post_returns_duplicate_slug_conflict(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    fake_use_case = FakeCreateBlogPostUseCase()

    async def execute(command: CreateBlogPostCommand) -> BlogPostResult:
        raise DuplicateBlogPostSlugError("duplicate slug")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_blog_app.dependency_overrides[get_create_blog_post_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_blog_client.post(
        "/api/v1/admin/blog/posts",
        json={
            "title": "Building APIs",
            "excerpt": "Excerpt",
            "content": "Content",
            "category_id": str(uuid4()),
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_blog_post_routes_require_authentication(blog_client) -> None:
    response = blog_client.get("/api/v1/admin/blog/posts")
    assert response.status_code == 401


def test_blog_post_routes_reject_unauthorized_role(
    authenticated_blog_app,
    authenticated_blog_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError("denied")

    authenticated_blog_app.dependency_overrides[require_content_access] = deny_access

    response = authenticated_blog_client.get(
        "/api/v1/admin/blog/posts",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_create_blog_post_returns_422_for_invalid_category_id(
    authenticated_blog_client,
) -> None:
    response = authenticated_blog_client.post(
        "/api/v1/admin/blog/posts",
        json={
            "title": "Building APIs",
            "excerpt": "Excerpt",
            "content": "Content",
            "category_id": "not-a-uuid",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_create_blog_post_returns_422_for_missing_required_fields(
    authenticated_blog_client,
) -> None:
    response = authenticated_blog_client.post(
        "/api/v1/admin/blog/posts",
        json={"title": "Building APIs"},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422
