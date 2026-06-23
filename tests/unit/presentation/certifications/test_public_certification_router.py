from datetime import UTC, date, datetime

from tests.unit.presentation.certifications.conftest import (
    FakeListPublicCertificationsUseCase,
)

from core.uuid7 import uuid7
from modules.certifications.application.dto.public_certification_results import (
    PublicCertificationListItemResult,
    PublicCertificationListResult,
    PublicCertificationTechnologyResult,
)
from modules.certifications.application.queries.public_certification_queries import (
    ListPublicCertificationsQuery,
)
from modules.certifications.presentation.public.dependencies.public_certification_dependencies import (  # noqa: E501
    get_list_public_certifications_use_case,
)


def test_public_certification_routes_are_registered(
    public_certification_client,
) -> None:
    paths = public_certification_client.app.openapi()["paths"]

    assert "/api/v1/public/certifications" in paths
    assert "get" in paths["/api/v1/public/certifications"]


def test_list_public_certifications_returns_paginated_response(
    public_certification_app,
    public_certification_client,
) -> None:
    certification_id = uuid7()
    technology_id = uuid7()
    fake_use_case = FakeListPublicCertificationsUseCase()

    async def execute(
        query: ListPublicCertificationsQuery,
    ) -> PublicCertificationListResult:
        assert query.page == 1
        assert query.page_size == 20
        assert query.featured is True
        return PublicCertificationListResult(
            items=[
                PublicCertificationListItemResult(
                    id=certification_id,
                    title="AWS Solutions Architect",
                    slug="aws-solutions-architect",
                    issuer="Amazon Web Services",
                    issued_at=date(2024, 6, 1),
                    expires_at=date(2027, 6, 1),
                    credential_id="ABC123",
                    credential_url="https://aws.amazon.com/verification",
                    is_featured=True,
                    badge_media_id=None,
                    badge_key="aws-solutions-architect",
                    badge_image_url="https://cdn.example.com/badges/aws.png",
                    technologies=[
                        PublicCertificationTechnologyResult(
                            technology_id=technology_id,
                            display_order=0,
                        )
                    ],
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
    public_certification_app.dependency_overrides[
        get_list_public_certifications_use_case
    ] = lambda: fake_use_case

    response = public_certification_client.get(
        "/api/v1/public/certifications?featured=true"
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert body["pages"] == 1
    assert len(body["items"]) == 1
    assert body["items"][0]["title"] == "AWS Solutions Architect"
    assert body["items"][0]["slug"] == "aws-solutions-architect"
    assert body["items"][0]["badge_key"] == "aws-solutions-architect"
    assert body["items"][0]["badge_image_url"] == "https://cdn.example.com/badges/aws.png"
    assert body["items"][0]["technologies"][0]["technology_id"] == str(
        technology_id
    )
    assert "created_by" not in body["items"][0]
    assert "updated_by" not in body["items"][0]


def test_list_public_certifications_does_not_require_authentication(
    public_certification_app,
    public_certification_client,
) -> None:
    fake_use_case = FakeListPublicCertificationsUseCase()

    async def execute(
        _query: ListPublicCertificationsQuery,
    ) -> PublicCertificationListResult:
        return PublicCertificationListResult(
            items=[],
            page=1,
            page_size=20,
            total=0,
            pages=0,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    public_certification_app.dependency_overrides[
        get_list_public_certifications_use_case
    ] = lambda: fake_use_case

    response = public_certification_client.get("/api/v1/public/certifications")

    assert response.status_code != 401
