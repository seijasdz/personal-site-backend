from functools import lru_cache
from typing import Any

from pydantic import SecretStr

from core.config import Settings
from tests.helpers.security import get_test_jwt_key_paths

VALID_DATABASE_URL = "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
VALID_REDIS_URL = "redis://localhost:6379/0"
VALID_TASKIQ_BROKER_URL = "redis://localhost:6379/1"
VALID_STORAGE_ENDPOINT = "http://localhost:9000"
VALID_STORAGE_BUCKET = "cmd-portfolio"
VALID_STORAGE_ACCESS_KEY = "minioadmin"
VALID_STORAGE_SECRET_KEY = "minioadmin"


def default_settings_kwargs() -> dict[str, object]:
    signing_key_path, verifying_key_path = get_test_jwt_key_paths()
    return {
        "database_url": SecretStr(VALID_DATABASE_URL),
        "redis_url": SecretStr(VALID_REDIS_URL),
        "taskiq_broker_url": SecretStr(VALID_TASKIQ_BROKER_URL),
        "jwt_signing_key_path": signing_key_path,
        "jwt_verifying_key_path": verifying_key_path,
        "storage_endpoint": VALID_STORAGE_ENDPOINT,
        "storage_bucket": VALID_STORAGE_BUCKET,
        "storage_access_key": VALID_STORAGE_ACCESS_KEY,
        "storage_secret_key": SecretStr(VALID_STORAGE_SECRET_KEY),
    }


def make_test_settings(**overrides: Any) -> Settings:
    return Settings(**{**default_settings_kwargs(), **overrides})


def settings_without_env_file(**overrides: Any) -> Settings:
    return Settings(_env_file=None, **overrides)  # pyright: ignore[reportCallIssue]


@lru_cache
def load_test_settings() -> Settings:
    return Settings(_env_file=None)  # pyright: ignore[reportCallIssue]


def clear_test_settings_cache() -> None:
    load_test_settings.cache_clear()
