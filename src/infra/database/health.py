from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from infra.database.engine import create_engine


@dataclass(frozen=True)
class DatabaseHealthResult:
    healthy: bool
    message: str


async def check_database_health(
    engine: AsyncEngine | None = None,
) -> DatabaseHealthResult:
    resolved_engine = engine or create_engine()

    try:
        async with resolved_engine.connect() as connection:
            result = await connection.execute(text("SELECT 1"))
            value = result.scalar()

            if value != 1:
                return DatabaseHealthResult(
                    healthy=False,
                    message="Unexpected database health check result",
                )

        return DatabaseHealthResult(
            healthy=True,
            message="Database connection successful",
        )
    except Exception as exc:
        return DatabaseHealthResult(
            healthy=False,
            message=str(exc),
        )
