from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from core.config import Settings, load_settings


def create_engine(settings: Settings | None = None) -> AsyncEngine:
    resolved_settings = settings or load_settings()
    database_url = resolved_settings.database_url.get_secret_value()
    return create_async_engine(database_url)
