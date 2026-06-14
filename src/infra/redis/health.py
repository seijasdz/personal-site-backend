from collections.abc import Awaitable
from dataclasses import dataclass
from typing import cast

from redis.asyncio import Redis

from infra.redis.client import create_redis_client


@dataclass(frozen=True)
class RedisHealthResult:
    healthy: bool
    message: str


async def check_redis_health(
    client: Redis | None = None,
) -> RedisHealthResult:
    resolved_client = client or create_redis_client()

    try:
        response = await cast(Awaitable[bool], resolved_client.ping())

        if response is not True:
            return RedisHealthResult(
                healthy=False,
                message="Unexpected Redis health check result",
            )

        return RedisHealthResult(
            healthy=True,
            message="Redis connection successful",
        )
    except Exception as exc:
        return RedisHealthResult(
            healthy=False,
            message=str(exc),
        )
