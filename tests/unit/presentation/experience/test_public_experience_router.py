from datetime import UTC, date, datetime

from tests.unit.presentation.experience.conftest import (
    FakeListPublicExperiencesUseCase,
)

from core.uuid7 import uuid7
from modules.experience.application.dto.public_experience_results import (
    PublicExperienceListItemResult,
    PublicExperienceListResult,
    PublicExperienceTechnologyResult,
)
from modules.experience.application.queries.public_experience_queries import (
    ListPublicExperiencesQuery,
)
from modules.experience.presentation.public.dependencies.public_experience_dependencies import (  # noqa: E501
    get_list_public_experiences_use_case,
)


def test_public_experience_routes_are_registered(
    public_experience_client,
) -> None:
    paths = public_experience_client.app.openapi()["paths"]

    assert "/api/v1/public/experiences" in paths
    assert "get" in paths["/api/v1/public/experiences"]


def test_list_public_experiences_returns_paginated_response(
    public_experience_app,
    public_experience_client,
) -> None:
    experience_id = uuid7()
    technology_id = uuid7()
    fake_use_case = FakeListPublicExperiencesUseCase()

    async def execute(query: ListPublicExperiencesQuery) -> PublicExperienceListResult:
        assert query.page == 1
        assert query.page_size == 20
        return PublicExperienceListResult(
            items=[
                PublicExperienceListItemResult(
                    id=experience_id,
                    company="Acme Corp",
                    company_url="https://acme.example.com",
                    position="Senior Engineer",
                    description="Built platform services.",
                    start_date=date(2024, 1, 1),
                    end_date=None,
                    is_current=True,
                    display_order=0,
                    logo_media_id=None,
                    technologies=[
                        PublicExperienceTechnologyResult(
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
    public_experience_app.dependency_overrides[get_list_public_experiences_use_case] = (
        lambda: fake_use_case
    )

    response = public_experience_client.get("/api/v1/public/experiences")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert body["pages"] == 1
    assert len(body["items"]) == 1
    assert body["items"][0]["company"] == "Acme Corp"
    assert body["items"][0]["technologies"][0]["technology_id"] == str(
        technology_id
    )
    assert "created_by" not in body["items"][0]
    assert "updated_by" not in body["items"][0]


def test_list_public_experiences_does_not_require_authentication(
    public_experience_app,
    public_experience_client,
) -> None:
    fake_use_case = FakeListPublicExperiencesUseCase()

    async def execute(_query: ListPublicExperiencesQuery) -> PublicExperienceListResult:
        return PublicExperienceListResult(
            items=[],
            page=1,
            page_size=20,
            total=0,
            pages=0,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    public_experience_app.dependency_overrides[get_list_public_experiences_use_case] = (
        lambda: fake_use_case
    )

    response = public_experience_client.get("/api/v1/public/experiences")

    assert response.status_code != 401
