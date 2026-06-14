from functools import lru_cache
from typing import Any

from pydantic import SecretStr

from core.config import Settings
from tests.helpers.security import get_test_jwt_key_paths

VALID_DATABASE_URL = "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
VALID_REDIS_URL = "redis://localhost:6379/0"
VALID_TASKIQ_BROKER_URL = "redis://localhost:6379/1"


def default_settings_kwargs() -> dict[str, object]:
    signing_key_path, verifying_key_path = get_test_jwt_key_paths()
    return {
        "database_url": SecretStr(VALID_DATABASE_URL),
        "redis_url": SecretStr(VALID_REDIS_URL),
        "taskiq_broker_url": SecretStr(VALID_TASKIQ_BROKER_URL),
        "jwt_signing_key_path": signing_key_path,
        "jwt_verifying_key_path": verifying_key_path,
    }


def make_test_settings(**overrides: Any) -> Settings:
    return Settings(**{**default_settings_kwargs(), **overrides})


@lru_cache
def load_test_settings() -> Settings:
    return Settings(_env_file=None)  # pyright: ignore[reportCallIssue]


def clear_test_settings_cache() -> None:
    load_test_settings.cache_clear()
