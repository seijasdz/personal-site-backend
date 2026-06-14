import pytest
from pydantic import SecretStr, ValidationError

from core.config import Settings, clear_settings_cache, load_settings

VALID_DATABASE_URL = (
    "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
)


@pytest.fixture(autouse=True)
def reset_settings_cache() -> None:
    clear_settings_cache()


def test_database_url_loads_from_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", VALID_DATABASE_URL)

    settings = load_settings()

    assert settings.database_url.get_secret_value() == VALID_DATABASE_URL


def test_empty_database_url_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "")

    with pytest.raises(ValidationError):
        load_settings()


def test_whitespace_database_url_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "   ")

    with pytest.raises(ValidationError):
        load_settings()


def test_invalid_database_url_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "not-a-valid-url")

    with pytest.raises(ValidationError):
        load_settings()


def test_non_postgresql_database_url_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./test.db")

    with pytest.raises(ValidationError):
        load_settings()


def test_settings_requires_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(ValidationError):
        Settings()  # pyright: ignore[reportCallIssue]


def test_database_url_is_secret() -> None:
    settings = Settings(
        database_url=SecretStr(VALID_DATABASE_URL),
        redis_url=SecretStr("redis://localhost:6379/0"),
        taskiq_broker_url=SecretStr("redis://localhost:6379/1"),
    )

    assert "password" not in repr(settings.database_url)
    assert settings.database_url.get_secret_value() == VALID_DATABASE_URL
