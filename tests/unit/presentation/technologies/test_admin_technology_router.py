from datetime import UTC, datetime

from tests.unit.presentation.technologies.conftest import (
    FakeCreateTechnologyUseCase,
    FakeDeleteTechnologyUseCase,
    FakeGetTechnologyUseCase,
    FakeListTechnologiesUseCase,
)

from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.technologies.application.commands.technology_commands import (
    CreateTechnologyCommand,
)
from modules.technologies.application.dto.technology_results import (
    TechnologyListItemResult,
    TechnologyListResult,
    TechnologyResult,
)
from modules.technologies.application.exceptions.technology_application_errors import (
    TechnologyNotFoundError,
)
from modules.technologies.application.queries.technology_queries import (
    GetTechnologyQuery,
    ListTechnologiesQuery,
)
from modules.technologies.domain.exceptions.technology_errors import (
    DuplicateTechnologySlugError,
)
from modules.technologies.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.technologies.presentation.dependencies.technology_dependencies import (
    get_create_technology_use_case,
    get_delete_technology_use_case,
    get_get_technology_use_case,
    get_list_technologies_use_case,
)
from shared.domain.enums.technology_category import TechnologyCategory


def test_admin_technology_routes_are_registered(
    authenticated_technology_client,
) -> None:
    paths = authenticated_technology_client.app.openapi()["paths"]

    assert "/api/v1/admin/technologies" in paths
    assert "/api/v1/admin/technologies/{technology_id}" in paths


def test_create_technology_returns_created_response(
    authenticated_technology_app,
    authenticated_technology_client,
    current_user,
) -> None:
    technology_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateTechnologyUseCase()

    async def execute(command: CreateTechnologyCommand) -> TechnologyResult:
        assert command.name == "Python"
        assert command.category == TechnologyCategory.LANGUAGE
        assert command.actor_id == current_user.id
        return TechnologyResult(
            technology_id=technology_id,
            name="Python",
            slug="python",
            description=None,
            website=None,
            category=TechnologyCategory.LANGUAGE,
            icon_media_id=None,
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_technology_app.dependency_overrides[
        get_create_technology_use_case
    ] = lambda: fake_use_case

    response = authenticated_technology_client.post(
        "/api/v1/admin/technologies",
        json={"name": "Python", "category": "language", "slug": "python"},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json()["slug"] == "python"


def test_create_technology_returns_422_for_invalid_icon_media_id(
    authenticated_technology_client,
) -> None:
    response = authenticated_technology_client.post(
        "/api/v1/admin/technologies",
        json={
            "name": "Python",
            "category": "language",
            "icon_media_id": "string",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_create_technology_accepts_empty_icon_media_id(
    authenticated_technology_app,
    authenticated_technology_client,
    current_user,
) -> None:
    technology_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateTechnologyUseCase()

    async def execute(command: CreateTechnologyCommand) -> TechnologyResult:
        assert command.icon_media_id is None
        return TechnologyResult(
            technology_id=technology_id,
            name="Python",
            slug="python",
            description=None,
            website=None,
            category=TechnologyCategory.LANGUAGE,
            icon_media_id=None,
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_technology_app.dependency_overrides[
        get_create_technology_use_case
    ] = lambda: fake_use_case

    response = authenticated_technology_client.post(
        "/api/v1/admin/technologies",
        json={"name": "Python", "category": "language", "icon_media_id": ""},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201


def test_create_technology_returns_409_for_duplicate_slug(
    authenticated_technology_app,
    authenticated_technology_client,
) -> None:
    fake_use_case = FakeCreateTechnologyUseCase()

    async def execute(_command: CreateTechnologyCommand) -> TechnologyResult:
        raise DuplicateTechnologySlugError(
            "Technology with the same slug already exists."
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_technology_app.dependency_overrides[
        get_create_technology_use_case
    ] = lambda: fake_use_case

    response = authenticated_technology_client.post(
        "/api/v1/admin/technologies",
        json={"name": "Python", "category": "language", "slug": "python"},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_get_technology_returns_404_when_not_found(
    authenticated_technology_app,
    authenticated_technology_client,
) -> None:
    fake_use_case = FakeGetTechnologyUseCase()

    async def execute(_query: GetTechnologyQuery) -> TechnologyResult:
        raise TechnologyNotFoundError("Technology not found.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_technology_app.dependency_overrides[get_get_technology_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_technology_client.get(
        f"/api/v1/admin/technologies/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_list_technologies_returns_paginated_response(
    authenticated_technology_app,
    authenticated_technology_client,
) -> None:
    fake_use_case = FakeListTechnologiesUseCase()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)

    async def execute(_query: ListTechnologiesQuery) -> TechnologyListResult:
        return TechnologyListResult(
            items=[
                TechnologyListItemResult(
                    technology_id=uuid7(),
                    name="Python",
                    slug="python",
                    category=TechnologyCategory.LANGUAGE,
                    icon_media_id=None,
                    created_at=created_at,
                    updated_at=created_at,
                )
            ],
            page=1,
            page_size=20,
            total=1,
            pages=1,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_technology_app.dependency_overrides[
        get_list_technologies_use_case
    ] = lambda: fake_use_case

    response = authenticated_technology_client.get(
        "/api/v1/admin/technologies",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_create_technology_returns_401_when_unauthenticated(
    technology_client,
) -> None:
    response = technology_client.post(
        "/api/v1/admin/technologies",
        json={"name": "Python", "category": "language"},
    )

    assert response.status_code == 401


def test_create_technology_returns_403_for_unauthorized_role(
    authenticated_technology_app,
    authenticated_technology_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError("Role is not authorized for content operations.")

    authenticated_technology_app.dependency_overrides[require_content_access] = (
        deny_access
    )

    response = authenticated_technology_client.post(
        "/api/v1/admin/technologies",
        json={"name": "Python", "category": "language"},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_delete_technology_returns_204(
    authenticated_technology_app,
    authenticated_technology_client,
) -> None:
    fake_use_case = FakeDeleteTechnologyUseCase()

    async def execute(_command) -> None:
        return None

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_technology_app.dependency_overrides[
        get_delete_technology_use_case
    ] = lambda: fake_use_case

    response = authenticated_technology_client.delete(
        f"/api/v1/admin/technologies/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 204
