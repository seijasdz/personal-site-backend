from datetime import UTC, date, datetime

from tests.unit.presentation.certifications.conftest import (
    FakeCreateCertificationUseCase,
    FakeDeleteCertificationUseCase,
    FakeGetCertificationUseCase,
    FakeListCertificationsUseCase,
)

from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.certifications.application.commands.certification_commands import (
    CreateCertificationCommand,
)
from modules.certifications.application.dto.certification_results import (
    CertificationListItemResult,
    CertificationListResult,
    CertificationResult,
)
from modules.certifications.application.exceptions.certification_application_errors import (  # noqa: E501
    CertificationNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.certifications.application.queries.certification_queries import (
    GetCertificationQuery,
    ListCertificationsQuery,
)
from modules.certifications.domain.exceptions.certification_errors import (
    DuplicateCertificationSlugError,
    DuplicateCertificationTechnologyError,
)
from modules.certifications.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.certifications.presentation.dependencies.certification_dependencies import (  # noqa: E501
    get_create_certification_use_case,
    get_delete_certification_use_case,
    get_get_certification_use_case,
    get_list_certifications_use_case,
)


def test_admin_certification_routes_are_registered(
    authenticated_certification_client,
) -> None:
    paths = authenticated_certification_client.app.openapi()["paths"]

    assert "/api/v1/admin/certifications" in paths
    assert "/api/v1/admin/certifications/{certification_id}" in paths


def test_create_certification_returns_created_response(
    authenticated_certification_app,
    authenticated_certification_client,
    current_user,
) -> None:
    certification_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateCertificationUseCase()

    async def execute(command: CreateCertificationCommand) -> CertificationResult:
        assert command.title == "AWS Solutions Architect"
        assert command.actor_id == current_user.id
        return CertificationResult(
            certification_id=certification_id,
            title="AWS Solutions Architect",
            slug="aws-solutions-architect",
            issuer="Amazon Web Services",
            issued_at=date(2024, 6, 1),
            expires_at=None,
            credential_id=None,
            credential_url=None,
            is_featured=True,
            badge_media_id=None,
            badge_key=None,
            badge_image_url=None,
            technologies=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_certification_app.dependency_overrides[
        get_create_certification_use_case
    ] = lambda: fake_use_case

    response = authenticated_certification_client.post(
        "/api/v1/admin/certifications",
        json={
            "title": "AWS Solutions Architect",
            "issuer": "Amazon Web Services",
            "issued_at": "2024-06-01",
            "is_featured": True,
            "slug": "aws-solutions-architect",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json()["slug"] == "aws-solutions-architect"


def test_create_certification_returns_409_for_duplicate_slug(
    authenticated_certification_app,
    authenticated_certification_client,
) -> None:
    fake_use_case = FakeCreateCertificationUseCase()

    async def execute(_command: CreateCertificationCommand) -> CertificationResult:
        raise DuplicateCertificationSlugError(
            "Certification with the same slug already exists."
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_certification_app.dependency_overrides[
        get_create_certification_use_case
    ] = lambda: fake_use_case

    response = authenticated_certification_client.post(
        "/api/v1/admin/certifications",
        json={
            "title": "AWS",
            "issuer": "AWS",
            "issued_at": "2024-06-01",
            "is_featured": False,
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_create_certification_returns_409_for_duplicate_technologies(
    authenticated_certification_app,
    authenticated_certification_client,
) -> None:
    fake_use_case = FakeCreateCertificationUseCase()

    async def execute(_command: CreateCertificationCommand) -> CertificationResult:
        raise DuplicateCertificationTechnologyError(
            "Duplicate technology assignments are not allowed."
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_certification_app.dependency_overrides[
        get_create_certification_use_case
    ] = lambda: fake_use_case

    response = authenticated_certification_client.post(
        "/api/v1/admin/certifications",
        json={
            "title": "AWS",
            "issuer": "AWS",
            "issued_at": "2024-06-01",
            "is_featured": False,
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_create_certification_returns_422_for_missing_technology(
    authenticated_certification_app,
    authenticated_certification_client,
) -> None:
    fake_use_case = FakeCreateCertificationUseCase()

    async def execute(_command: CreateCertificationCommand) -> CertificationResult:
        raise TechnologyReferenceNotFoundError("Referenced technology was not found.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_certification_app.dependency_overrides[
        get_create_certification_use_case
    ] = lambda: fake_use_case

    response = authenticated_certification_client.post(
        "/api/v1/admin/certifications",
        json={
            "title": "AWS",
            "issuer": "AWS",
            "issued_at": "2024-06-01",
            "is_featured": False,
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_get_certification_returns_404_when_not_found(
    authenticated_certification_app,
    authenticated_certification_client,
) -> None:
    fake_use_case = FakeGetCertificationUseCase()

    async def execute(_query: GetCertificationQuery) -> CertificationResult:
        raise CertificationNotFoundError("Certification not found.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_certification_app.dependency_overrides[
        get_get_certification_use_case
    ] = lambda: fake_use_case

    response = authenticated_certification_client.get(
        f"/api/v1/admin/certifications/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_list_certifications_returns_paginated_response(
    authenticated_certification_app,
    authenticated_certification_client,
) -> None:
    fake_use_case = FakeListCertificationsUseCase()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)

    async def execute(_query: ListCertificationsQuery) -> CertificationListResult:
        return CertificationListResult(
            items=[
                CertificationListItemResult(
                    certification_id=uuid7(),
                    title="AWS",
                    slug="aws",
                    issuer="AWS",
                    issued_at=date(2024, 6, 1),
                    expires_at=None,
                    is_featured=True,
                    badge_key="aws-solutions-architect",
                    badge_image_url="https://cdn.example.com/badges/aws.png",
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
    authenticated_certification_app.dependency_overrides[
        get_list_certifications_use_case
    ] = lambda: fake_use_case

    response = authenticated_certification_client.get(
        "/api/v1/admin/certifications",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_create_certification_returns_401_when_unauthenticated(
    certification_client,
) -> None:
    response = certification_client.post(
        "/api/v1/admin/certifications",
        json={
            "title": "AWS",
            "issuer": "AWS",
            "issued_at": "2024-06-01",
            "is_featured": False,
        },
    )

    assert response.status_code == 401


def test_create_certification_returns_403_for_unauthorized_role(
    authenticated_certification_app,
    authenticated_certification_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError("Role is not authorized for content operations.")

    authenticated_certification_app.dependency_overrides[require_content_access] = (
        deny_access
    )

    response = authenticated_certification_client.post(
        "/api/v1/admin/certifications",
        json={
            "title": "AWS",
            "issuer": "AWS",
            "issued_at": "2024-06-01",
            "is_featured": False,
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_delete_certification_returns_204(
    authenticated_certification_app,
    authenticated_certification_client,
) -> None:
    fake_use_case = FakeDeleteCertificationUseCase()

    async def execute(_command) -> None:
        return None

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_certification_app.dependency_overrides[
        get_delete_certification_use_case
    ] = lambda: fake_use_case

    response = authenticated_certification_client.delete(
        f"/api/v1/admin/certifications/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 204
