from collections.abc import Iterator

import pytest
from pydantic import SecretStr, ValidationError

from core.config import (
    Environment,
    LogLevel,
    Settings,
    clear_settings_cache,
    load_settings,
)


@pytest.fixture(autouse=True)
def reset_settings_cache() -> Iterator[None]:
    clear_settings_cache()
    yield
    clear_settings_cache()


def test_load_settings_with_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_NAME", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("DEBUG", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    settings = load_settings()

    assert settings.app_name == "CMD Portfolio Backend"
    assert settings.app_env == Environment.LOCAL
    assert settings.debug is True
    assert settings.log_level == LogLevel.INFO


def test_load_settings_from_environment_variables(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("APP_NAME", "Test Backend")
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DEBUG", "false")
    monkeypatch.setenv("LOG_LEVEL", "WARNING")

    settings = load_settings()

    assert settings.app_name == "Test Backend"
    assert settings.app_env == Environment.DEVELOPMENT
    assert settings.debug is False
    assert settings.log_level == LogLevel.WARNING


def test_debug_defaults_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DEBUG", raising=False)
    monkeypatch.setenv("APP_ENV", "production")

    settings = load_settings()

    assert settings.debug is False


def test_invalid_app_env_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "invalid")

    with pytest.raises(ValidationError):
        load_settings()


def test_invalid_log_level_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "verbose")

    with pytest.raises(ValidationError):
        load_settings()


def test_production_debug_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("DEBUG", "true")

    with pytest.raises(ValidationError):
        load_settings()


def test_settings_are_immutable() -> None:
    settings = Settings(
        database_url=SecretStr(
            "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
        ),
        redis_url=SecretStr("redis://localhost:6379/0"),
        taskiq_broker_url=SecretStr("redis://localhost:6379/1"),
    )

    with pytest.raises(ValidationError):
        settings.app_name = "Changed Name"


def test_load_settings_is_cached(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "Cached Backend")

    first = load_settings()
    monkeypatch.setenv("APP_NAME", "Changed Backend")
    second = load_settings()

    assert first is second
    assert second.app_name == "Cached Backend"


def test_clear_settings_cache_reloads_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("APP_NAME", "Initial Backend")
    initial = load_settings()

    monkeypatch.setenv("APP_NAME", "Reloaded Backend")
    clear_settings_cache()
    reloaded = load_settings()

    assert initial.app_name == "Initial Backend"
    assert reloaded.app_name == "Reloaded Backend"
    assert initial is not reloaded
