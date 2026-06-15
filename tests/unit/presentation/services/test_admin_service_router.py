from datetime import UTC, datetime

from tests.unit.presentation.services.conftest import (
    FakeCreateServiceUseCase,
    FakeDeleteServiceUseCase,
    FakeGetServiceUseCase,
    FakeListServicesUseCase,
)

from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.services.application.commands.service_commands import CreateServiceCommand
from modules.services.application.dto.service_results import (
    ServiceListItemResult,
    ServiceListResult,
    ServiceResult,
)
from modules.services.application.exceptions.service_application_errors import (
    ServiceNotFoundError,
)
from modules.services.application.queries.service_queries import (
    GetServiceQuery,
    ListServicesQuery,
)
from modules.services.domain.exceptions.service_errors import DuplicateServiceSlugError
from modules.services.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.services.presentation.dependencies.service_dependencies import (
    get_create_service_use_case,
    get_delete_service_use_case,
    get_get_service_use_case,
    get_list_services_use_case,
)


def test_admin_service_routes_are_registered(
    authenticated_service_client,
) -> None:
    paths = authenticated_service_client.app.openapi()["paths"]

    assert "/api/v1/admin/services" in paths
    assert "/api/v1/admin/services/{service_id}" in paths


def test_create_service_returns_created_response(
    authenticated_service_app,
    authenticated_service_client,
    current_user,
) -> None:
    service_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateServiceUseCase()

    async def execute(command: CreateServiceCommand) -> ServiceResult:
        assert command.title == "Backend Development"
        assert command.actor_id == current_user.id
        return ServiceResult(
            service_id=service_id,
            title="Backend Development",
            slug="backend",
            summary="Summary",
            description="Description",
            icon_key="backend",
            display_order=0,
            is_active=True,
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_service_app.dependency_overrides[
        get_create_service_use_case
    ] = lambda: fake_use_case

    response = authenticated_service_client.post(
        "/api/v1/admin/services",
        json={
            "title": "Backend Development",
            "summary": "Summary",
            "description": "Description",
            "icon_key": "backend",
            "display_order": 0,
            "is_active": True,
            "slug": "backend",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json()["slug"] == "backend"


def test_create_service_returns_409_for_duplicate_slug(
    authenticated_service_app,
    authenticated_service_client,
) -> None:
    fake_use_case = FakeCreateServiceUseCase()

    async def execute(_command: CreateServiceCommand) -> ServiceResult:
        raise DuplicateServiceSlugError("Service with the same slug already exists.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_service_app.dependency_overrides[
        get_create_service_use_case
    ] = lambda: fake_use_case

    response = authenticated_service_client.post(
        "/api/v1/admin/services",
        json={
            "title": "Backend",
            "summary": "Summary",
            "description": "Description",
            "icon_key": "backend",
            "display_order": 0,
            "is_active": True,
            "slug": "backend",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_get_service_returns_404_when_not_found(
    authenticated_service_app,
    authenticated_service_client,
) -> None:
    fake_use_case = FakeGetServiceUseCase()

    async def execute(_query: GetServiceQuery) -> ServiceResult:
        raise ServiceNotFoundError("Service not found.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_service_app.dependency_overrides[
        get_get_service_use_case
    ] = lambda: fake_use_case

    response = authenticated_service_client.get(
        f"/api/v1/admin/services/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_list_services_returns_paginated_response(
    authenticated_service_app,
    authenticated_service_client,
) -> None:
    fake_use_case = FakeListServicesUseCase()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)

    async def execute(_query: ListServicesQuery) -> ServiceListResult:
        return ServiceListResult(
            items=[
                ServiceListItemResult(
                    service_id=uuid7(),
                    title="Backend",
                    slug="backend",
                    icon_key="backend",
                    display_order=0,
                    is_active=True,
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
    authenticated_service_app.dependency_overrides[
        get_list_services_use_case
    ] = lambda: fake_use_case

    response = authenticated_service_client.get(
        "/api/v1/admin/services",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_create_service_returns_401_when_unauthenticated(
    service_client,
) -> None:
    response = service_client.post(
        "/api/v1/admin/services",
        json={
            "title": "Backend",
            "summary": "Summary",
            "description": "Description",
            "icon_key": "backend",
            "display_order": 0,
            "is_active": True,
        },
    )

    assert response.status_code == 401


def test_create_service_returns_403_for_unauthorized_role(
    authenticated_service_app,
    authenticated_service_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError("Role is not authorized for content operations.")

    authenticated_service_app.dependency_overrides[require_content_access] = (
        deny_access
    )

    response = authenticated_service_client.post(
        "/api/v1/admin/services",
        json={
            "title": "Backend",
            "summary": "Summary",
            "description": "Description",
            "icon_key": "backend",
            "display_order": 0,
            "is_active": True,
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_delete_service_returns_204(
    authenticated_service_app,
    authenticated_service_client,
) -> None:
    fake_use_case = FakeDeleteServiceUseCase()

    async def execute(_command) -> None:
        return None

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_service_app.dependency_overrides[
        get_delete_service_use_case
    ] = lambda: fake_use_case

    response = authenticated_service_client.delete(
        f"/api/v1/admin/services/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 204
