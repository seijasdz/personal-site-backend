from functools import lru_cache

from core.config import Settings


@lru_cache
def load_test_settings() -> Settings:
    return Settings(_env_file=None)  # pyright: ignore[reportCallIssue]


def clear_test_settings_cache() -> None:
    load_test_settings.cache_clear()
