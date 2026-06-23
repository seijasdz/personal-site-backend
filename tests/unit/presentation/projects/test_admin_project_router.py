from datetime import UTC, datetime

from tests.unit.presentation.projects.conftest import (
    FakeArchiveProjectUseCase,
    FakeCreateProjectUseCase,
    FakeDeleteProjectUseCase,
    FakeGetProjectUseCase,
    FakeListProjectsUseCase,
    FakePublishProjectUseCase,
)

from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.projects.application.commands.project_commands import CreateProjectCommand
from modules.projects.application.dto.project_results import (
    ProjectListItemResult,
    ProjectListResult,
    ProjectResult,
)
from modules.projects.application.exceptions.project_application_errors import (  # noqa: E501
    ProjectNotFoundError,
)
from modules.projects.application.queries.project_queries import (
    GetProjectQuery,
    ListProjectsQuery,
)
from modules.projects.domain.exceptions.project_errors import DuplicateProjectSlugError
from modules.projects.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.projects.presentation.dependencies.project_dependencies import (  # noqa: E501
    get_archive_project_use_case,
    get_create_project_use_case,
    get_delete_project_use_case,
    get_get_project_use_case,
    get_list_projects_use_case,
    get_publish_project_use_case,
)
from shared.domain.enums.project_type import ProjectType
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


def test_admin_project_routes_are_registered(
    authenticated_project_client,
) -> None:
    paths = authenticated_project_client.app.openapi()["paths"]

    assert "/api/v1/admin/projects" in paths
    assert "/api/v1/admin/projects/{project_id}" in paths
    assert "/api/v1/admin/projects/{project_id}/publish" in paths
    assert "/api/v1/admin/projects/{project_id}/archive" in paths


def test_create_project_returns_created_response(
    authenticated_project_app,
    authenticated_project_client,
    current_user,
) -> None:
    project_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateProjectUseCase()

    async def execute(command: CreateProjectCommand) -> ProjectResult:
        assert command.title == "Portfolio Platform"
        assert command.actor_id == current_user.id
        return ProjectResult(
            project_id=project_id,
            title="Portfolio Platform",
            slug="portfolio-platform",
            summary="Summary",
            description="Description",
            project_type=ProjectType.PROFESSIONAL,
            publication_status=PublicationStatus.DRAFT,
            is_featured=False,
            publish_at=None,
            seo_meta=SeoMeta(),
            cover_media_id=None,
            links=[],
            metrics=[],
            gallery_media=[],
            snapshot=[],
            challenge=None,
            solution=None,
            outcome=None,
            architecture_notes=None,
            technologies=[],
            related_projects=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_project_app.dependency_overrides[get_create_project_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_project_client.post(
        "/api/v1/admin/projects",
        json={
            "title": "Portfolio Platform",
            "summary": "Summary",
            "description": "Description",
            "project_type": "professional",
            "slug": "portfolio-platform",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json()["project_id"] == str(project_id)


def test_get_project_returns_not_found(
    authenticated_project_app,
    authenticated_project_client,
) -> None:
    fake_use_case = FakeGetProjectUseCase()

    async def execute(query: GetProjectQuery) -> ProjectResult:
        raise ProjectNotFoundError(f"Project not found: {query.project_id!r}.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_project_app.dependency_overrides[get_get_project_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_project_client.get(
        f"/api/v1/admin/projects/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_publish_project_returns_ok(
    authenticated_project_app,
    authenticated_project_client,
    current_user,
) -> None:
    project_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakePublishProjectUseCase()

    async def execute(command) -> ProjectResult:
        return ProjectResult(
            project_id=project_id,
            title="Portfolio Platform",
            slug="portfolio-platform",
            summary="Summary",
            description="Description",
            project_type=ProjectType.PROFESSIONAL,
            publication_status=PublicationStatus.PUBLISHED,
            is_featured=False,
            publish_at=None,
            seo_meta=SeoMeta(),
            cover_media_id=None,
            links=[],
            metrics=[],
            gallery_media=[],
            snapshot=[],
            challenge=None,
            solution=None,
            outcome=None,
            architecture_notes=None,
            technologies=[],
            related_projects=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_project_app.dependency_overrides[get_publish_project_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_project_client.post(
        f"/api/v1/admin/projects/{project_id}/publish",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["publication_status"] == "published"


def test_archive_project_returns_ok(
    authenticated_project_app,
    authenticated_project_client,
    current_user,
) -> None:
    project_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeArchiveProjectUseCase()

    async def execute(command) -> ProjectResult:
        return ProjectResult(
            project_id=project_id,
            title="Portfolio Platform",
            slug="portfolio-platform",
            summary="Summary",
            description="Description",
            project_type=ProjectType.PROFESSIONAL,
            publication_status=PublicationStatus.ARCHIVED,
            is_featured=False,
            publish_at=None,
            seo_meta=SeoMeta(),
            cover_media_id=None,
            links=[],
            metrics=[],
            gallery_media=[],
            snapshot=[],
            challenge=None,
            solution=None,
            outcome=None,
            architecture_notes=None,
            technologies=[],
            related_projects=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_project_app.dependency_overrides[get_archive_project_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_project_client.post(
        f"/api/v1/admin/projects/{project_id}/archive",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["publication_status"] == "archived"


def test_delete_project_returns_no_content(
    authenticated_project_app,
    authenticated_project_client,
) -> None:
    fake_use_case = FakeDeleteProjectUseCase()

    async def execute(command) -> None:
        return None

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_project_app.dependency_overrides[get_delete_project_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_project_client.delete(
        f"/api/v1/admin/projects/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 204


def test_list_projects_returns_paginated_response(
    authenticated_project_app,
    authenticated_project_client,
) -> None:
    fake_use_case = FakeListProjectsUseCase()

    async def execute(query: ListProjectsQuery) -> ProjectListResult:
        assert query.page == 1
        return ProjectListResult(
            items=[
                ProjectListItemResult(
                    project_id=uuid7(),
                    title="Portfolio Platform",
                    slug="portfolio-platform",
                    summary="Summary",
                    project_type=ProjectType.PROFESSIONAL,
                    publication_status=PublicationStatus.DRAFT,
                    is_featured=False,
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
    authenticated_project_app.dependency_overrides[get_list_projects_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_project_client.get(
        "/api/v1/admin/projects",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_create_project_returns_duplicate_slug_conflict(
    authenticated_project_app,
    authenticated_project_client,
) -> None:
    fake_use_case = FakeCreateProjectUseCase()

    async def execute(command: CreateProjectCommand) -> ProjectResult:
        raise DuplicateProjectSlugError("duplicate slug")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_project_app.dependency_overrides[get_create_project_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_project_client.post(
        "/api/v1/admin/projects",
        json={
            "title": "Portfolio Platform",
            "summary": "Summary",
            "description": "Description",
            "project_type": "professional",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_project_routes_require_authentication(project_client) -> None:
    response = project_client.get("/api/v1/admin/projects")
    assert response.status_code == 401


def test_project_routes_reject_unauthorized_role(
    authenticated_project_app,
    authenticated_project_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError("denied")

    authenticated_project_app.dependency_overrides[require_content_access] = deny_access

    response = authenticated_project_client.get(
        "/api/v1/admin/projects",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403
