from unittest.mock import AsyncMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from infra.database.health import DatabaseHealthResult
from infra.redis.health import RedisHealthResult
from presentation.health.router import router


def _make_test_client() -> TestClient:
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)


def test_health_router_is_registered() -> None:
    app = FastAPI()
    app.include_router(router)

    assert "/health" in app.openapi()["paths"]


@patch(
    "presentation.health.router.check_redis_health",
    new_callable=AsyncMock,
)
@patch(
    "presentation.health.router.check_database_health",
    new_callable=AsyncMock,
)
def test_get_health_returns_healthy_response(
    mock_check_database_health: AsyncMock,
    mock_check_redis_health: AsyncMock,
) -> None:
    mock_check_database_health.return_value = DatabaseHealthResult(
        healthy=True,
        message="Database connection successful",
    )
    mock_check_redis_health.return_value = RedisHealthResult(
        healthy=True,
        message="Redis connection successful",
    )

    response = _make_test_client().get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "healthy": True,
        "database": {
            "healthy": True,
            "message": "Database connection successful",
        },
        "redis": {
            "healthy": True,
            "message": "Redis connection successful",
        },
    }


@patch(
    "presentation.health.router.check_redis_health",
    new_callable=AsyncMock,
)
@patch(
    "presentation.health.router.check_database_health",
    new_callable=AsyncMock,
)
def test_get_health_returns_unhealthy_when_database_is_unhealthy(
    mock_check_database_health: AsyncMock,
    mock_check_redis_health: AsyncMock,
) -> None:
    mock_check_database_health.return_value = DatabaseHealthResult(
        healthy=False,
        message="connection refused",
    )
    mock_check_redis_health.return_value = RedisHealthResult(
        healthy=True,
        message="Redis connection successful",
    )

    response = _make_test_client().get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "healthy": False,
        "database": {
            "healthy": False,
            "message": "connection refused",
        },
        "redis": {
            "healthy": True,
            "message": "Redis connection successful",
        },
    }


@patch(
    "presentation.health.router.check_redis_health",
    new_callable=AsyncMock,
)
@patch(
    "presentation.health.router.check_database_health",
    new_callable=AsyncMock,
)
def test_get_health_returns_unhealthy_when_redis_is_unhealthy(
    mock_check_database_health: AsyncMock,
    mock_check_redis_health: AsyncMock,
) -> None:
    mock_check_database_health.return_value = DatabaseHealthResult(
        healthy=True,
        message="Database connection successful",
    )
    mock_check_redis_health.return_value = RedisHealthResult(
        healthy=False,
        message="connection refused",
    )

    response = _make_test_client().get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "healthy": False,
        "database": {
            "healthy": True,
            "message": "Database connection successful",
        },
        "redis": {
            "healthy": False,
            "message": "connection refused",
        },
    }
