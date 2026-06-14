from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from redis.asyncio import Redis

from infra.redis.health import RedisHealthResult, check_redis_health


def _mock_redis(
    *,
    ping_response: object = True,
    ping_error: Exception | None = None,
) -> Redis:
    mock_client = MagicMock(spec=Redis)
    if ping_error is not None:
        mock_client.ping = AsyncMock(side_effect=ping_error)
    else:
        mock_client.ping = AsyncMock(return_value=ping_response)
    return mock_client


@pytest.mark.asyncio
async def test_check_redis_health_returns_healthy_result() -> None:
    result = await check_redis_health(_mock_redis())

    assert result == RedisHealthResult(
        healthy=True,
        message="Redis connection successful",
    )


@pytest.mark.asyncio
async def test_check_redis_health_returns_unhealthy_on_ping_failure() -> None:
    result = await check_redis_health(
        _mock_redis(ping_error=ConnectionError("connection refused"))
    )

    assert result.healthy is False
    assert result.message == "connection refused"


@pytest.mark.asyncio
async def test_check_redis_health_returns_unhealthy_on_unexpected_result() -> None:
    result = await check_redis_health(_mock_redis(ping_response=False))

    assert result == RedisHealthResult(
        healthy=False,
        message="Unexpected Redis health check result",
    )


@pytest.mark.asyncio
@patch("infra.redis.health.create_redis_client")
async def test_check_redis_health_accepts_optional_client(
    mock_create_redis_client: MagicMock,
) -> None:
    mock_ping = AsyncMock(return_value=True)
    mock_client = MagicMock(spec=Redis)
    mock_client.ping = mock_ping
    mock_create_redis_client.return_value = MagicMock(spec=Redis)

    result = await check_redis_health(mock_client)

    assert result.healthy is True
    mock_create_redis_client.assert_not_called()
    mock_ping.assert_awaited_once_with()
