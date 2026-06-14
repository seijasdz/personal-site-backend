import pytest
from pydantic import SecretStr, ValidationError

from core.config import Settings, clear_settings_cache, load_settings

VALID_DATABASE_URL = (
    "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
)
VALID_REDIS_URL = "redis://localhost:6379/0"


@pytest.fixture(autouse=True)
def reset_settings_cache() -> None:
    clear_settings_cache()


def test_redis_url_loads_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REDIS_URL", VALID_REDIS_URL)

    settings = load_settings()

    assert settings.redis_url.get_secret_value() == VALID_REDIS_URL


def test_empty_redis_url_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REDIS_URL", "")

    with pytest.raises(ValidationError):
        load_settings()


def test_whitespace_redis_url_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REDIS_URL", "   ")

    with pytest.raises(ValidationError):
        load_settings()


def test_invalid_redis_url_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REDIS_URL", "not-a-valid-url")

    with pytest.raises(ValidationError):
        load_settings()


def test_non_redis_scheme_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REDIS_URL", "http://localhost:6379")

    with pytest.raises(ValidationError):
        load_settings()


def test_rediss_scheme_is_accepted(monkeypatch: pytest.MonkeyPatch) -> None:
    rediss_url = "rediss://localhost:6379/0"
    monkeypatch.setenv("REDIS_URL", rediss_url)

    settings = load_settings()

    assert settings.redis_url.get_secret_value() == rediss_url


def test_settings_requires_redis_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("REDIS_URL", raising=False)

    with pytest.raises(ValidationError):
        Settings()  # pyright: ignore[reportCallIssue]


def test_redis_url_is_secret() -> None:
    settings = Settings(
        database_url=SecretStr(VALID_DATABASE_URL),
        redis_url=SecretStr(VALID_REDIS_URL),
        taskiq_broker_url=SecretStr("redis://localhost:6379/1"),
    )

    assert "6379" not in repr(settings.redis_url)
    assert settings.redis_url.get_secret_value() == VALID_REDIS_URL
