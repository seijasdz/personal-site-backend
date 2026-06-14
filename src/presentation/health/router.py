from fastapi import APIRouter

from infra.database.health import check_database_health
from infra.redis.health import check_redis_health
from shared.health.responses import ComponentHealthResponse, HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def get_health() -> HealthResponse:
    database_result = await check_database_health()
    redis_result = await check_redis_health()

    return HealthResponse(
        healthy=database_result.healthy and redis_result.healthy,
        database=ComponentHealthResponse(
            healthy=database_result.healthy,
            message=database_result.message,
        ),
        redis=ComponentHealthResponse(
            healthy=redis_result.healthy,
            message=redis_result.message,
        ),
    )
