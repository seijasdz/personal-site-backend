from datetime import UTC, date, datetime

from tests.unit.presentation.experience.conftest import (
    FakeCreateExperienceEntryUseCase,
    FakeDeleteExperienceEntryUseCase,
    FakeGetExperienceEntryUseCase,
    FakeListExperienceEntriesUseCase,
)

from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.experience.application.commands.experience_commands import (
    CreateExperienceEntryCommand,
)
from modules.experience.application.dto.experience_results import (
    ExperienceEntryListItemResult,
    ExperienceEntryListResult,
    ExperienceEntryResult,
)
from modules.experience.application.exceptions.experience_application_errors import (
    ExperienceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.experience.application.queries.experience_queries import (
    GetExperienceEntryQuery,
    ListExperienceEntriesQuery,
)
from modules.experience.domain.exceptions.experience_errors import (
    DuplicateExperienceTechnologyError,
)
from modules.experience.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.experience.presentation.dependencies.experience_dependencies import (
    get_create_experience_entry_use_case,
    get_delete_experience_entry_use_case,
    get_get_experience_entry_use_case,
    get_list_experience_entries_use_case,
)


def test_admin_experience_routes_are_registered(
    authenticated_experience_client,
) -> None:
    paths = authenticated_experience_client.app.openapi()["paths"]

    assert "/api/v1/admin/experiences" in paths
    assert "/api/v1/admin/experiences/{experience_id}" in paths


def test_create_experience_returns_created_response(
    authenticated_experience_app,
    authenticated_experience_client,
    current_user,
) -> None:
    experience_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateExperienceEntryUseCase()

    async def execute(
        command: CreateExperienceEntryCommand,
    ) -> ExperienceEntryResult:
        assert command.company == "Acme Corp"
        assert command.actor_id == current_user.id
        return ExperienceEntryResult(
            experience_id=experience_id,
            company="Acme Corp",
            company_url=None,
            position="Engineer",
            description="Description",
            start_date=command.start_date,
            end_date=None,
            is_current=True,
            display_order=0,
            logo_media_id=None,
            technologies=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_experience_app.dependency_overrides[
        get_create_experience_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_experience_client.post(
        "/api/v1/admin/experiences",
        json={
            "company": "Acme Corp",
            "position": "Engineer",
            "description": "Description",
            "start_date": "2024-01-01",
            "is_current": True,
            "display_order": 0,
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json()["company"] == "Acme Corp"


def test_create_experience_returns_409_for_duplicate_technologies(
    authenticated_experience_app,
    authenticated_experience_client,
) -> None:
    fake_use_case = FakeCreateExperienceEntryUseCase()

    async def execute(
        _command: CreateExperienceEntryCommand,
    ) -> ExperienceEntryResult:
        raise DuplicateExperienceTechnologyError(
            "Duplicate technology assignments are not allowed."
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_experience_app.dependency_overrides[
        get_create_experience_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_experience_client.post(
        "/api/v1/admin/experiences",
        json={
            "company": "Acme Corp",
            "position": "Engineer",
            "description": "Description",
            "start_date": "2024-01-01",
            "is_current": True,
            "display_order": 0,
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_create_experience_returns_422_for_missing_technology(
    authenticated_experience_app,
    authenticated_experience_client,
) -> None:
    fake_use_case = FakeCreateExperienceEntryUseCase()

    async def execute(
        _command: CreateExperienceEntryCommand,
    ) -> ExperienceEntryResult:
        raise TechnologyReferenceNotFoundError("Referenced technology was not found.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_experience_app.dependency_overrides[
        get_create_experience_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_experience_client.post(
        "/api/v1/admin/experiences",
        json={
            "company": "Acme Corp",
            "position": "Engineer",
            "description": "Description",
            "start_date": "2024-01-01",
            "is_current": True,
            "display_order": 0,
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_get_experience_returns_404_when_not_found(
    authenticated_experience_app,
    authenticated_experience_client,
) -> None:
    fake_use_case = FakeGetExperienceEntryUseCase()

    async def execute(_query: GetExperienceEntryQuery) -> ExperienceEntryResult:
        raise ExperienceNotFoundError("Experience entry not found.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_experience_app.dependency_overrides[
        get_get_experience_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_experience_client.get(
        f"/api/v1/admin/experiences/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_list_experiences_returns_paginated_response(
    authenticated_experience_app,
    authenticated_experience_client,
) -> None:
    fake_use_case = FakeListExperienceEntriesUseCase()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)

    async def execute(
        _query: ListExperienceEntriesQuery,
    ) -> ExperienceEntryListResult:
        return ExperienceEntryListResult(
            items=[
                ExperienceEntryListItemResult(
                    experience_id=uuid7(),
                    company="Acme Corp",
                    position="Engineer",
                    start_date=date(2024, 1, 1),
                    end_date=None,
                    is_current=True,
                    display_order=0,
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
    authenticated_experience_app.dependency_overrides[
        get_list_experience_entries_use_case
    ] = lambda: fake_use_case

    response = authenticated_experience_client.get(
        "/api/v1/admin/experiences",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_create_experience_returns_401_when_unauthenticated(
    experience_client,
) -> None:
    response = experience_client.post(
        "/api/v1/admin/experiences",
        json={
            "company": "Acme Corp",
            "position": "Engineer",
            "description": "Description",
            "start_date": "2024-01-01",
            "is_current": True,
            "display_order": 0,
        },
    )

    assert response.status_code == 401


def test_create_experience_returns_403_for_unauthorized_role(
    authenticated_experience_app,
    authenticated_experience_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError("Role is not authorized for content operations.")

    authenticated_experience_app.dependency_overrides[require_content_access] = (
        deny_access
    )

    response = authenticated_experience_client.post(
        "/api/v1/admin/experiences",
        json={
            "company": "Acme Corp",
            "position": "Engineer",
            "description": "Description",
            "start_date": "2024-01-01",
            "is_current": True,
            "display_order": 0,
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_delete_experience_returns_204(
    authenticated_experience_app,
    authenticated_experience_client,
) -> None:
    fake_use_case = FakeDeleteExperienceEntryUseCase()

    async def execute(_command) -> None:
        return None

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_experience_app.dependency_overrides[
        get_delete_experience_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_experience_client.delete(
        f"/api/v1/admin/experiences/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 204
