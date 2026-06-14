from unittest.mock import MagicMock, patch

from pydantic import SecretStr
from redis.asyncio import Redis

from core.config import Environment, LogLevel, Settings
from infra.redis import create_redis_client

VALID_DATABASE_URL = (
    "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
)
VALID_REDIS_URL = "redis://localhost:6379/0"
VALID_TASKIQ_BROKER_URL = "redis://localhost:6379/1"
CUSTOM_REDIS_URL = "redis://redis.example.com:6380/1"


def _make_settings(*, redis_url: str = VALID_REDIS_URL) -> Settings:
    return Settings(
        app_env=Environment.TEST,
        log_level=LogLevel.INFO,
        debug=True,
        database_url=SecretStr(VALID_DATABASE_URL),
        redis_url=SecretStr(redis_url),
        taskiq_broker_url=SecretStr(VALID_TASKIQ_BROKER_URL),
    )


@patch("infra.redis.client.Redis.from_url")
def test_create_redis_client_returns_redis_instance(
    mock_from_url: MagicMock,
) -> None:
    mock_client = MagicMock(spec=Redis)
    mock_from_url.return_value = mock_client

    client = create_redis_client(_make_settings())

    assert client is mock_client


@patch("infra.redis.client.Redis.from_url")
def test_create_redis_client_uses_redis_url_from_settings(
    mock_from_url: MagicMock,
) -> None:
    mock_from_url.return_value = MagicMock(spec=Redis)

    create_redis_client(_make_settings())

    mock_from_url.assert_called_once_with(VALID_REDIS_URL)


@patch("infra.redis.client.Redis.from_url")
def test_create_redis_client_accepts_optional_settings(
    mock_from_url: MagicMock,
) -> None:
    mock_from_url.return_value = MagicMock(spec=Redis)

    create_redis_client(_make_settings(redis_url=CUSTOM_REDIS_URL))

    mock_from_url.assert_called_once_with(CUSTOM_REDIS_URL)


@patch("infra.redis.client.load_settings")
@patch("infra.redis.client.Redis.from_url")
def test_create_redis_client_uses_load_settings_by_default(
    mock_from_url: MagicMock,
    mock_load_settings: MagicMock,
) -> None:
    mock_from_url.return_value = MagicMock(spec=Redis)
    mock_load_settings.return_value = _make_settings(redis_url=CUSTOM_REDIS_URL)

    create_redis_client()

    mock_load_settings.assert_called_once_with()
    mock_from_url.assert_called_once_with(CUSTOM_REDIS_URL)
