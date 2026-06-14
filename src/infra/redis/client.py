from redis.asyncio import Redis

from core.config import Settings, load_settings


def create_redis_client(settings: Settings | None = None) -> Redis:
    resolved_settings = settings or load_settings()
    redis_url = resolved_settings.redis_url.get_secret_value()
    return Redis.from_url(redis_url)
