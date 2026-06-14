from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from infra.database.health import DatabaseHealthResult, check_database_health


def _mock_engine(
    *,
    scalar_value: int | None = 1,
    connect_error: Exception | None = None,
    execute_error: Exception | None = None,
) -> AsyncEngine:
    mock_connection = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar.return_value = scalar_value
    if execute_error is not None:
        mock_connection.execute = AsyncMock(side_effect=execute_error)
    else:
        mock_connection.execute = AsyncMock(return_value=mock_result)

    mock_context = AsyncMock()
    if connect_error is not None:
        mock_context.__aenter__ = AsyncMock(side_effect=connect_error)
    else:
        mock_context.__aenter__ = AsyncMock(return_value=mock_connection)
    mock_context.__aexit__ = AsyncMock(return_value=None)

    mock_engine = MagicMock(spec=AsyncEngine)
    mock_engine.connect.return_value = mock_context
    return mock_engine


@pytest.mark.asyncio
async def test_check_database_health_returns_healthy_result() -> None:
    result = await check_database_health(_mock_engine())

    assert result == DatabaseHealthResult(
        healthy=True,
        message="Database connection successful",
    )


@pytest.mark.asyncio
async def test_check_database_health_returns_unhealthy_on_connect_failure() -> None:
    result = await check_database_health(
        _mock_engine(connect_error=ConnectionError("connection refused"))
    )

    assert result.healthy is False
    assert result.message == "connection refused"


@pytest.mark.asyncio
async def test_check_database_health_returns_unhealthy_on_execute_failure() -> None:
    result = await check_database_health(
        _mock_engine(execute_error=RuntimeError("query failed"))
    )

    assert result.healthy is False
    assert result.message == "query failed"


@pytest.mark.asyncio
async def test_check_database_health_returns_unhealthy_on_unexpected_result() -> None:
    result = await check_database_health(_mock_engine(scalar_value=0))

    assert result == DatabaseHealthResult(
        healthy=False,
        message="Unexpected database health check result",
    )
