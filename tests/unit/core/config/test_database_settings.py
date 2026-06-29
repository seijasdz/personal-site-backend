import pytest
from pydantic import ValidationError

from core.config import Settings
from tests.helpers.settings import load_test_settings, make_test_settings

VALID_DATABASE_URL = "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"


def test_database_url_loads_from_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", VALID_DATABASE_URL)

    settings = load_test_settings()

    assert settings.database_url.get_secret_value() == VALID_DATABASE_URL


def test_empty_database_url_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "")

    with pytest.raises(ValidationError):
        load_test_settings()


def test_whitespace_database_url_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "   ")

    with pytest.raises(ValidationError):
        load_test_settings()


def test_invalid_database_url_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "not-a-valid-url")

    with pytest.raises(ValidationError):
        load_test_settings()


def test_non_postgresql_database_url_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./test.db")

    with pytest.raises(ValidationError):
        load_test_settings()


def test_postgres_scheme_database_url_is_normalized(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgres://user:password@db.example.com:5432/cmd_portfolio",
    )

    settings = load_test_settings()

    assert settings.database_url.get_secret_value() == (
        "postgresql+asyncpg://user:password@db.example.com:5432/cmd_portfolio"
    )


def test_postgresql_scheme_database_url_is_normalized(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://user:password@db.example.com:5432/cmd_portfolio",
    )

    settings = load_test_settings()

    assert settings.database_url.get_secret_value() == (
        "postgresql+asyncpg://user:password@db.example.com:5432/cmd_portfolio"
    )


def test_asyncpg_database_url_is_unchanged(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", VALID_DATABASE_URL)

    settings = load_test_settings()

    assert settings.database_url.get_secret_value() == VALID_DATABASE_URL


def test_non_async_postgresql_driver_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg2://user:password@localhost:5432/cmd_portfolio",
    )

    with pytest.raises(ValidationError):
        load_test_settings()


def test_settings_requires_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # pyright: ignore[reportCallIssue]


def test_database_url_is_secret() -> None:
    settings = make_test_settings()

    assert "password" not in repr(settings.database_url)
    assert settings.database_url.get_secret_value() == VALID_DATABASE_URL
