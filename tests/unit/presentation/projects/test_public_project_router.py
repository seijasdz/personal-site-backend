from datetime import UTC, datetime

from tests.unit.presentation.projects.conftest import (
    FakeGetPublicProjectBySlugUseCase,
    FakeGetPublicRelatedProjectsUseCase,
    FakeListPublicProjectsUseCase,
)

from core.uuid7 import uuid7
from modules.projects.application.dto.public_project_results import (
    PublicProjectListItemResult,
    PublicProjectListResult,
)
from modules.projects.application.exceptions.project_application_errors import (
    ProjectNotFoundError,
)
from modules.projects.application.queries.public_project_queries import (
    GetPublicProjectBySlugQuery,
    GetPublicRelatedProjectsQuery,
    ListPublicProjectsQuery,
)
from modules.projects.presentation.public.dependencies.public_project_dependencies import (  # noqa: E501
    get_get_public_project_by_slug_use_case,
    get_get_public_related_projects_use_case,
    get_list_public_projects_use_case,
)
from shared.domain.enums.project_type import ProjectType


def test_public_project_routes_are_registered(public_project_client) -> None:
    paths = public_project_client.app.openapi()["paths"]

    assert "/api/v1/public/projects" in paths
    assert "/api/v1/public/projects/{slug}" in paths
    assert "/api/v1/public/projects/{slug}/related" in paths


def test_public_project_openapi_schema_includes_v2_fields(public_project_client) -> None:
    schema = public_project_client.app.openapi()["components"]["schemas"][
        "PublicProjectResponse"
    ]["properties"]

    assert "gallery_media" in schema
    assert "snapshot" in schema
    assert "challenge" in schema
    assert "solution" in schema
    assert "outcome" in schema
    assert "architecture_notes" in schema


def test_admin_project_openapi_schema_includes_v2_fields(
    authenticated_project_client,
) -> None:
    schema = authenticated_project_client.app.openapi()["components"]["schemas"][
        "ProjectResponse"
    ]["properties"]

    assert "gallery_media" in schema
    assert "snapshot" in schema
    assert "challenge" in schema
    assert "solution" in schema
    assert "outcome" in schema
    assert "architecture_notes" in schema

    link_type = authenticated_project_client.app.openapi()["components"]["schemas"][
        "ProjectLinkType"
    ]["enum"]
    assert "github" in link_type
    assert "demo" in link_type


def test_list_public_projects_returns_paginated_response(
    public_project_app,
    public_project_client,
) -> None:
    fake_use_case = FakeListPublicProjectsUseCase()

    async def execute(query: ListPublicProjectsQuery) -> PublicProjectListResult:
        assert query.page == 1
        assert query.page_size == 20
        return PublicProjectListResult(
            items=[
                PublicProjectListItemResult(
                    id=uuid7(),
                    title="Portfolio Platform",
                    slug="portfolio-platform",
                    summary="Summary",
                    project_type=ProjectType.PROFESSIONAL,
                    is_featured=False,
                    cover_media_id=None,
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
    public_project_app.dependency_overrides[get_list_public_projects_use_case] = (
        lambda: fake_use_case
    )

    response = public_project_client.get("/api/v1/public/projects")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert body["pages"] == 1
    assert len(body["items"]) == 1


def test_get_public_project_returns_not_found(
    public_project_app,
    public_project_client,
) -> None:
    fake_use_case = FakeGetPublicProjectBySlugUseCase()

    async def execute(query: GetPublicProjectBySlugQuery):
        raise ProjectNotFoundError(f"Project not found: {query.slug!r}.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    public_project_app.dependency_overrides[get_get_public_project_by_slug_use_case] = (
        lambda: fake_use_case
    )

    response = public_project_client.get("/api/v1/public/projects/missing-project")

    assert response.status_code == 404


def test_get_public_related_projects_returns_ok(
    public_project_app,
    public_project_client,
) -> None:
    fake_use_case = FakeGetPublicRelatedProjectsUseCase()

    async def execute(query: GetPublicRelatedProjectsQuery):
        assert query.slug == "portfolio-platform"
        assert query.limit == 5
        from modules.search.application.dto.discovery_results import (
            RelatedContentListResult,
        )

        return RelatedContentListResult(items=[])

    fake_use_case.execute = execute  # type: ignore[method-assign]
    public_project_app.dependency_overrides[
        get_get_public_related_projects_use_case
    ] = lambda: fake_use_case

    response = public_project_client.get(
        "/api/v1/public/projects/portfolio-platform/related"
    )

    assert response.status_code == 200
    assert response.json() == {"items": []}


def test_public_project_routes_do_not_require_authentication(
    public_project_app,
    public_project_client,
) -> None:
    fake_use_case = FakeListPublicProjectsUseCase()

    async def execute(query: ListPublicProjectsQuery) -> PublicProjectListResult:
        return PublicProjectListResult(
            items=[],
            page=query.page,
            page_size=query.page_size,
            total=0,
            pages=0,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    public_project_app.dependency_overrides[get_list_public_projects_use_case] = (
        lambda: fake_use_case
    )

    response = public_project_client.get("/api/v1/public/projects")

    assert response.status_code == 200
