from functools import lru_cache
from pathlib import Path
from typing import Annotated, Any, Self

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

from core.config.auth_cookie import (
    AuthRefreshTokenCookieSameSite,
    normalize_auth_refresh_token_cookie_samesite,
    resolve_auth_refresh_token_cookie_secure,
)
from core.config.cors import parse_allowed_origins
from core.config.database import validate_database_url
from core.config.environment import Environment, LogLevel
from core.config.observability import validate_observability_header
from core.config.security import (
    normalize_optional_jwt_key_path,
    normalize_optional_jwt_key_pem,
    validate_token_ttl_seconds,
)
from core.config.storage import (
    validate_storage_access_key,
    validate_storage_bucket,
    validate_storage_endpoint,
    validate_storage_secret_key,
)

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
    jwt_signing_key: SecretStr | None = Field(default=None)
    jwt_verifying_key: SecretStr | None = Field(default=None)
    jwt_signing_key_path: Path | None = Field(default=None)
    jwt_verifying_key_path: Path | None = Field(default=None)
    jwt_access_token_ttl_seconds: int = Field(default=900)
    jwt_refresh_token_ttl_seconds: int = Field(default=604_800)
    auth_refresh_token_cookie_name: str = Field(default="refresh_token")
    auth_refresh_token_cookie_path: str = Field(default="/")
    auth_refresh_token_cookie_samesite: AuthRefreshTokenCookieSameSite = Field(
        default="lax"
    )
    auth_refresh_token_cookie_secure: bool | None = Field(default=None)
    auth_refresh_token_cookie_domain: str | None = Field(default=None)
    jwt_issuer: str = Field(default="cmd-portfolio-backend")
    jwt_audience: str = Field(default="cmd-portfolio-api")
    cors_allowed_origins: Annotated[list[str], NoDecode]
    storage_endpoint: str
    storage_bucket: str
    storage_access_key: str
    storage_secret_key: SecretStr
    storage_region: str = Field(default="us-east-1")
    storage_use_ssl: bool = Field(default=False)
    observability_disabled: bool = Field(default=False)
    error_tracking_enabled: bool = Field(default=False)
    analytics_enabled: bool = Field(default=False)
    performance_monitoring_enabled: bool = Field(default=False)
    request_id_header: str = Field(default="X-Request-ID")
    correlation_id_header: str = Field(default="X-Correlation-ID")

    @field_validator("request_id_header", mode="before")
    @classmethod
    def validate_request_id_header_field(cls, value: object) -> str:
        return validate_observability_header(value, field_name="REQUEST_ID_HEADER")

    @field_validator("correlation_id_header", mode="before")
    @classmethod
    def validate_correlation_id_header_field(cls, value: object) -> str:
        return validate_observability_header(
            value,
            field_name="CORRELATION_ID_HEADER",
        )

    @field_validator("database_url", mode="before")
    @classmethod
    def validate_database_url_field(cls, value: object) -> str:
        return validate_database_url(value)

    @field_validator("jwt_signing_key", mode="before")
    @classmethod
    def validate_jwt_signing_key_field(cls, value: object) -> SecretStr | None:
        return normalize_optional_jwt_key_pem(value, field_name="JWT_SIGNING_KEY")

    @field_validator("jwt_verifying_key", mode="before")
    @classmethod
    def validate_jwt_verifying_key_field(cls, value: object) -> SecretStr | None:
        return normalize_optional_jwt_key_pem(value, field_name="JWT_VERIFYING_KEY")

    @field_validator("jwt_signing_key_path", mode="before")
    @classmethod
    def validate_jwt_signing_key_path_field(cls, value: object) -> Path | None:
        return normalize_optional_jwt_key_path(
            value,
            field_name="JWT_SIGNING_KEY_PATH",
        )

    @field_validator("jwt_verifying_key_path", mode="before")
    @classmethod
    def validate_jwt_verifying_key_path_field(cls, value: object) -> Path | None:
        return normalize_optional_jwt_key_path(
            value,
            field_name="JWT_VERIFYING_KEY_PATH",
        )

    @field_validator("jwt_access_token_ttl_seconds", mode="before")
    @classmethod
    def validate_jwt_access_token_ttl_seconds_field(cls, value: object) -> int:
        return validate_token_ttl_seconds(
            value,
            field_name="JWT_ACCESS_TOKEN_TTL_SECONDS",
        )

    @field_validator("jwt_refresh_token_ttl_seconds", mode="before")
    @classmethod
    def validate_jwt_refresh_token_ttl_seconds_field(cls, value: object) -> int:
        return validate_token_ttl_seconds(
            value,
            field_name="JWT_REFRESH_TOKEN_TTL_SECONDS",
        )

    @field_validator("auth_refresh_token_cookie_samesite", mode="before")
    @classmethod
    def validate_auth_refresh_token_cookie_samesite_field(
        cls,
        value: object,
    ) -> AuthRefreshTokenCookieSameSite:
        return normalize_auth_refresh_token_cookie_samesite(value)

    @field_validator("auth_refresh_token_cookie_path", mode="before")
    @classmethod
    def validate_auth_refresh_token_cookie_path_field(cls, value: object) -> str:
        normalized = str(value).strip()
        if not normalized.startswith("/"):
            raise ValueError("AUTH_REFRESH_TOKEN_COOKIE_PATH must start with '/'.")
        return normalized

    @field_validator("cors_allowed_origins", mode="before")
    @classmethod
    def validate_cors_allowed_origins_field(cls, value: object) -> list[str]:
        return parse_allowed_origins(value)

    @field_validator("storage_endpoint", mode="before")
    @classmethod
    def validate_storage_endpoint_field(cls, value: object) -> str:
        return validate_storage_endpoint(value)

    @field_validator("storage_bucket", mode="before")
    @classmethod
    def validate_storage_bucket_field(cls, value: object) -> str:
        return validate_storage_bucket(value)

    @field_validator("storage_access_key", mode="before")
    @classmethod
    def validate_storage_access_key_field(cls, value: object) -> str:
        return validate_storage_access_key(value)

    @field_validator("storage_secret_key", mode="before")
    @classmethod
    def validate_storage_secret_key_field(cls, value: object) -> SecretStr:
        return validate_storage_secret_key(value)

    @model_validator(mode="after")
    def validate_jwt_key_material(self) -> Self:
        from core.security.ed25519_keys import Ed25519KeyLoader

        has_signing_pem = self.jwt_signing_key is not None
        has_verifying_pem = self.jwt_verifying_key is not None

        if has_signing_pem != has_verifying_pem:
            raise ValueError(
                "JWT_SIGNING_KEY and JWT_VERIFYING_KEY must both be set "
                "when configuring JWT keys from environment variables."
            )

        if has_signing_pem and has_verifying_pem:
            signing_key = self.jwt_signing_key
            verifying_key = self.jwt_verifying_key
            assert signing_key is not None
            assert verifying_key is not None
            Ed25519KeyLoader.load_from_pem(
                signing_key_pem=signing_key.get_secret_value(),
                verifying_key_pem=verifying_key.get_secret_value(),
            )
            return self

        if self.jwt_signing_key_path is None or self.jwt_verifying_key_path is None:
            raise ValueError(
                "JWT keys must be configured via JWT_SIGNING_KEY and "
                "JWT_VERIFYING_KEY or JWT_SIGNING_KEY_PATH and "
                "JWT_VERIFYING_KEY_PATH."
            )

        Ed25519KeyLoader.load(
            signing_key_path=self.jwt_signing_key_path,
            verifying_key_path=self.jwt_verifying_key_path,
        )
        return self

    @model_validator(mode="before")
    @classmethod
    def prefer_jwt_pem_over_paths(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        def _has_pem(*keys: str) -> bool:
            for key in keys:
                value = data.get(key)
                if value is None:
                    continue
                if isinstance(value, SecretStr):
                    if value.get_secret_value().strip():
                        return True
                elif str(value).strip():
                    return True
            return False

        if _has_pem("jwt_signing_key", "JWT_SIGNING_KEY") and _has_pem(
            "jwt_verifying_key",
            "JWT_VERIFYING_KEY",
        ):
            return {
                key: value
                for key, value in data.items()
                if str(key).lower()
                not in {"jwt_signing_key_path", "jwt_verifying_key_path"}
            }

        return data

    @model_validator(mode="before")
    @classmethod
    def strip_dev_only_env_vars(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        return {
            key: value
            for key, value in data.items()
            if not str(key).lower().startswith("seed_")
        }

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
        resolved_secure = resolve_auth_refresh_token_cookie_secure(
            app_env=self.app_env,
            configured=self.auth_refresh_token_cookie_secure,
        )
        if self.auth_refresh_token_cookie_samesite == "none" and not resolved_secure:
            raise ValueError(
                "AUTH_REFRESH_TOKEN_COOKIE_SECURE must be true when SameSite is none."
            )
        return self


@lru_cache
def load_settings() -> Settings:
    return Settings()  # pyright: ignore[reportCallIssue]


def clear_settings_cache() -> None:
    load_settings.cache_clear()
