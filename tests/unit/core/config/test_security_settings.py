import pytest
from pydantic import SecretStr, ValidationError

from tests.helpers.security import get_test_jwt_key_paths
from tests.helpers.settings import (
    clear_test_settings_cache,
    load_test_settings,
    make_test_settings,
    settings_without_env_file,
)

VALID_STORAGE_ENDPOINT = "http://localhost:9000"
VALID_STORAGE_BUCKET = "cmd-portfolio"
VALID_STORAGE_ACCESS_KEY = "minioadmin"
VALID_STORAGE_SECRET_KEY = "minioadmin"


def test_load_settings_includes_jwt_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    signing_key_path, verifying_key_path = get_test_jwt_key_paths()
    monkeypatch.setenv("JWT_SIGNING_KEY_PATH", str(signing_key_path))
    monkeypatch.setenv("JWT_VERIFYING_KEY_PATH", str(verifying_key_path))

    settings = load_test_settings()

    assert settings.jwt_signing_key_path == signing_key_path
    assert settings.jwt_verifying_key_path == verifying_key_path
    assert settings.jwt_access_token_ttl_seconds == 900
    assert settings.jwt_refresh_token_ttl_seconds == 604_800
    assert settings.jwt_issuer == "cmd-portfolio-backend"
    assert settings.jwt_audience == "cmd-portfolio-api"


def test_jwt_key_paths_must_exist(tmp_path) -> None:
    missing = tmp_path / "missing.pem"

    with pytest.raises(ValidationError):
        make_test_settings(jwt_signing_key_path=missing)


def test_jwt_access_token_ttl_must_be_positive() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(jwt_access_token_ttl_seconds=0)


def test_jwt_refresh_token_ttl_must_be_positive() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(jwt_refresh_token_ttl_seconds=-1)


def test_jwt_settings_from_environment_variables(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    signing_key_path, verifying_key_path = get_test_jwt_key_paths()
    monkeypatch.setenv("JWT_SIGNING_KEY_PATH", str(signing_key_path))
    monkeypatch.setenv("JWT_VERIFYING_KEY_PATH", str(verifying_key_path))
    monkeypatch.setenv("JWT_ACCESS_TOKEN_TTL_SECONDS", "1200")
    monkeypatch.setenv("JWT_REFRESH_TOKEN_TTL_SECONDS", "3600")
    monkeypatch.setenv("JWT_ISSUER", "test-issuer")
    monkeypatch.setenv("JWT_AUDIENCE", "test-audience")
    clear_test_settings_cache()

    settings = load_test_settings()

    assert settings.jwt_access_token_ttl_seconds == 1200
    assert settings.jwt_refresh_token_ttl_seconds == 3600
    assert settings.jwt_issuer == "test-issuer"
    assert settings.jwt_audience == "test-audience"


def test_settings_require_all_jwt_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("JWT_SIGNING_KEY_PATH", raising=False)
    monkeypatch.delenv("JWT_VERIFYING_KEY_PATH", raising=False)

    with pytest.raises(ValidationError) as exc_info:
        settings_without_env_file(
            database_url=SecretStr(
                "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
            ),
            redis_url=SecretStr("redis://localhost:6379/0"),
            taskiq_broker_url=SecretStr("redis://localhost:6379/1"),
            storage_endpoint=VALID_STORAGE_ENDPOINT,
            storage_bucket=VALID_STORAGE_BUCKET,
            storage_access_key=VALID_STORAGE_ACCESS_KEY,
            storage_secret_key=SecretStr(VALID_STORAGE_SECRET_KEY),
        )

    missing_fields = {
        error["loc"][0]
        for error in exc_info.value.errors()
        if error["type"] == "missing"
    }
    assert "jwt_signing_key_path" in missing_fields
    assert "jwt_verifying_key_path" in missing_fields
