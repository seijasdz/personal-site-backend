import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from modules.search.application.dto.search_results import SearchListResult
from modules.search.application.queries.public_search_queries import PublicSearchQuery
from modules.search.application.use_cases.public_search_use_case import PublicSearchUseCase
from modules.search.presentation.public.dependencies.public_search_dependencies import (
    get_public_search_use_case,
)
from modules.search.presentation.public.routers.public_search_router import router


class FakePublicSearchUseCase:
    async def execute(self, query: PublicSearchQuery) -> SearchListResult:
        raise NotImplementedError


@pytest.fixture
def public_search_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router, prefix="/api/v1")
    return app


@pytest.fixture
def public_search_client(public_search_app: FastAPI) -> TestClient:
    return TestClient(public_search_app)


def test_public_search_route_is_registered(public_search_client) -> None:
    paths = public_search_client.app.openapi()["paths"]

    assert "/api/v1/public/search" in paths


def test_public_search_returns_ok(
    public_search_app,
    public_search_client,
) -> None:
    fake_use_case = FakePublicSearchUseCase()

    async def execute(query: PublicSearchQuery) -> SearchListResult:
        assert query.query == "portfolio"
        assert query.page == 1
        assert query.page_size == 20
        return SearchListResult(
            items=[],
            page=1,
            page_size=20,
            total=0,
            pages=0,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    public_search_app.dependency_overrides[get_public_search_use_case] = (
        lambda: fake_use_case
    )

    response = public_search_client.get("/api/v1/public/search", params={"q": "portfolio"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 0
    assert body["items"] == []
