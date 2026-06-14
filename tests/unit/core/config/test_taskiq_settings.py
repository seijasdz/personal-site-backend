import pytest
from pydantic import SecretStr, ValidationError

from core.config import Settings, clear_settings_cache, load_settings

VALID_DATABASE_URL = (
    "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
)
VALID_REDIS_URL = "redis://localhost:6379/0"
VALID_TASKIQ_BROKER_URL = "redis://localhost:6379/1"


@pytest.fixture(autouse=True)
def reset_settings_cache() -> None:
    clear_settings_cache()


def test_taskiq_broker_url_loads_from_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TASKIQ_BROKER_URL", VALID_TASKIQ_BROKER_URL)

    settings = load_settings()

    assert settings.taskiq_broker_url.get_secret_value() == VALID_TASKIQ_BROKER_URL


def test_empty_taskiq_broker_url_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TASKIQ_BROKER_URL", "")

    with pytest.raises(ValidationError):
        load_settings()


def test_whitespace_taskiq_broker_url_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TASKIQ_BROKER_URL", "   ")

    with pytest.raises(ValidationError):
        load_settings()


def test_invalid_taskiq_broker_url_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TASKIQ_BROKER_URL", "not-a-valid-url")

    with pytest.raises(ValidationError):
        load_settings()


def test_non_redis_taskiq_broker_scheme_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TASKIQ_BROKER_URL", "http://localhost:6379")

    with pytest.raises(ValidationError):
        load_settings()


def test_rediss_taskiq_broker_scheme_is_accepted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rediss_url = "rediss://localhost:6379/1"
    monkeypatch.setenv("TASKIQ_BROKER_URL", rediss_url)

    settings = load_settings()

    assert settings.taskiq_broker_url.get_secret_value() == rediss_url


def test_settings_requires_taskiq_broker_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("TASKIQ_BROKER_URL", raising=False)

    with pytest.raises(ValidationError):
        Settings()  # pyright: ignore[reportCallIssue]


def test_taskiq_broker_url_is_secret() -> None:
    settings = Settings(
        database_url=SecretStr(VALID_DATABASE_URL),
        redis_url=SecretStr(VALID_REDIS_URL),
        taskiq_broker_url=SecretStr(VALID_TASKIQ_BROKER_URL),
    )

    assert "6379" not in repr(settings.taskiq_broker_url)
    assert settings.taskiq_broker_url.get_secret_value() == VALID_TASKIQ_BROKER_URL
