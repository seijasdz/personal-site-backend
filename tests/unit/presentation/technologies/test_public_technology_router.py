from datetime import UTC, datetime

from tests.unit.presentation.technologies.conftest import (
    FakeGetPublicTechnologyBySlugUseCase,
    FakeListPublicTechnologiesUseCase,
)

from core.uuid7 import uuid7
from modules.technologies.application.dto.public_technology_results import (
    PublicTechnologyListItemResult,
    PublicTechnologyListResult,
    PublicTechnologyResult,
)
from modules.technologies.application.exceptions.technology_application_errors import (
    TechnologyNotFoundError,
)
from modules.technologies.application.queries.public_technology_queries import (
    GetPublicTechnologyBySlugQuery,
    ListPublicTechnologiesQuery,
)
from modules.technologies.presentation.public.dependencies.public_technology_dependencies import (  # noqa: E501
    get_get_public_technology_by_slug_use_case,
    get_list_public_technologies_use_case,
)
from shared.domain.enums.technology_category import TechnologyCategory


def test_public_technology_routes_are_registered(public_technology_client) -> None:
    paths = public_technology_client.app.openapi()["paths"]

    assert "/api/v1/public/technologies" in paths
    assert "/api/v1/public/technologies/{slug}" in paths
    assert "get" in paths["/api/v1/public/technologies"]
    assert "get" in paths["/api/v1/public/technologies/{slug}"]


def test_list_public_technologies_returns_paginated_response(
    public_technology_app,
    public_technology_client,
) -> None:
    technology_id = uuid7()
    fake_use_case = FakeListPublicTechnologiesUseCase()

    async def execute(
        query: ListPublicTechnologiesQuery,
    ) -> PublicTechnologyListResult:
        assert query.page == 1
        assert query.page_size == 20
        return PublicTechnologyListResult(
            items=[
                PublicTechnologyListItemResult(
                    id=technology_id,
                    name="Python",
                    slug="python",
                    category=TechnologyCategory.LANGUAGE,
                    icon_media_id=None,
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
    public_technology_app.dependency_overrides[
        get_list_public_technologies_use_case
    ] = lambda: fake_use_case

    response = public_technology_client.get("/api/v1/public/technologies")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert body["pages"] == 1
    assert len(body["items"]) == 1
    assert body["items"][0]["name"] == "Python"
    assert body["items"][0]["slug"] == "python"
    assert body["items"][0]["category"] == TechnologyCategory.LANGUAGE.value
    assert "created_by" not in body["items"][0]
    assert "updated_by" not in body["items"][0]
    assert "description" not in body["items"][0]
    assert "website" not in body["items"][0]


def test_get_public_technology_returns_detail(
    public_technology_app,
    public_technology_client,
) -> None:
    technology_id = uuid7()
    fake_use_case = FakeGetPublicTechnologyBySlugUseCase()

    async def execute(
        query: GetPublicTechnologyBySlugQuery,
    ) -> PublicTechnologyResult:
        assert query.slug == "python"
        return PublicTechnologyResult(
            id=technology_id,
            name="Python",
            slug="python",
            description="Python language",
            website="https://python.org",
            category=TechnologyCategory.LANGUAGE,
            icon_media_id=None,
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
            updated_at=datetime(2026, 1, 1, tzinfo=UTC),
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    public_technology_app.dependency_overrides[
        get_get_public_technology_by_slug_use_case
    ] = lambda: fake_use_case

    response = public_technology_client.get("/api/v1/public/technologies/python")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(technology_id)
    assert body["name"] == "Python"
    assert body["slug"] == "python"
    assert body["description"] == "Python language"
    assert body["website"] == "https://python.org"
    assert "created_by" not in body
    assert "updated_by" not in body


def test_get_public_technology_returns_not_found(
    public_technology_app,
    public_technology_client,
) -> None:
    fake_use_case = FakeGetPublicTechnologyBySlugUseCase()

    async def execute(query: GetPublicTechnologyBySlugQuery):
        raise TechnologyNotFoundError(f"Technology not found: {query.slug!r}.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    public_technology_app.dependency_overrides[
        get_get_public_technology_by_slug_use_case
    ] = lambda: fake_use_case

    response = public_technology_client.get("/api/v1/public/technologies/missing-tech")

    assert response.status_code == 404


def test_list_public_technologies_does_not_require_authentication(
    public_technology_app,
    public_technology_client,
) -> None:
    fake_use_case = FakeListPublicTechnologiesUseCase()

    async def execute(
        _query: ListPublicTechnologiesQuery,
    ) -> PublicTechnologyListResult:
        return PublicTechnologyListResult(
            items=[],
            page=1,
            page_size=20,
            total=0,
            pages=0,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    public_technology_app.dependency_overrides[
        get_list_public_technologies_use_case
    ] = lambda: fake_use_case

    response = public_technology_client.get("/api/v1/public/technologies")

    assert response.status_code != 401
