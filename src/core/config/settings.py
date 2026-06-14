from functools import lru_cache
from pathlib import Path
from typing import Any, Self

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from core.config.database import validate_database_url
from core.config.environment import Environment, LogLevel
from core.config.redis import validate_redis_url
from core.config.taskiq import validate_taskiq_broker_url

# settings.py lives at src/core/config/settings.py — parents[3] is the project root.
_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="forbid",
        frozen=True,
    )

    app_name: str = Field(default="CMD Portfolio Backend")
    app_env: Environment = Field(default=Environment.LOCAL)
    debug: bool = Field(default=False)
    log_level: LogLevel = Field(default=LogLevel.INFO)
    database_url: SecretStr
    redis_url: SecretStr
    taskiq_broker_url: SecretStr

    @field_validator("database_url", mode="before")
    @classmethod
    def validate_database_url_field(cls, value: object) -> str:
        return validate_database_url(value)

    @field_validator("redis_url", mode="before")
    @classmethod
    def validate_redis_url_field(cls, value: object) -> str:
        return validate_redis_url(value)

    @field_validator("taskiq_broker_url", mode="before")
    @classmethod
    def validate_taskiq_broker_url_field(cls, value: object) -> str:
        return validate_taskiq_broker_url(value)

    @model_validator(mode="before")
    @classmethod
    def apply_environment_defaults(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        if "debug" in data or "DEBUG" in data:
            return data

        env_raw = data.get("app_env", data.get("APP_ENV", Environment.LOCAL))
        try:
            environment = Environment(str(env_raw))
        except ValueError:
            return data

        return {**data, "debug": environment.is_debug}

    @model_validator(mode="after")
    def validate_environment_constraints(self) -> Self:
        if self.app_env == Environment.PRODUCTION and self.debug:
            raise ValueError("DEBUG must be disabled in production")
        return self


@lru_cache
def load_settings() -> Settings:
    return Settings()  # pyright: ignore[reportCallIssue]


def clear_settings_cache() -> None:
    load_settings.cache_clear()
