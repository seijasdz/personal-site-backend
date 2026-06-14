from unittest.mock import MagicMock, patch

from pydantic import SecretStr
from taskiq_redis import ListQueueBroker

from core.config import Environment, LogLevel, Settings
from infra.taskiq import create_taskiq_broker

VALID_DATABASE_URL = (
    "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
)
VALID_REDIS_URL = "redis://localhost:6379/0"
VALID_TASKIQ_BROKER_URL = "redis://localhost:6379/1"
CUSTOM_TASKIQ_BROKER_URL = "redis://redis.example.com:6380/2"


def _make_settings(
    *,
    taskiq_broker_url: str = VALID_TASKIQ_BROKER_URL,
) -> Settings:
    return Settings(
        app_env=Environment.TEST,
        log_level=LogLevel.INFO,
        debug=True,
        database_url=SecretStr(VALID_DATABASE_URL),
        redis_url=SecretStr(VALID_REDIS_URL),
        taskiq_broker_url=SecretStr(taskiq_broker_url),
    )


@patch("infra.taskiq.broker.ListQueueBroker")
def test_create_taskiq_broker_returns_list_queue_broker(
    mock_list_queue_broker: MagicMock,
) -> None:
    mock_broker = MagicMock(spec=ListQueueBroker)
    mock_list_queue_broker.return_value = mock_broker

    broker = create_taskiq_broker(_make_settings())

    assert broker is mock_broker


@patch("infra.taskiq.broker.ListQueueBroker")
def test_create_taskiq_broker_uses_taskiq_broker_url_from_settings(
    mock_list_queue_broker: MagicMock,
) -> None:
    mock_list_queue_broker.return_value = MagicMock(spec=ListQueueBroker)

    create_taskiq_broker(_make_settings())

    mock_list_queue_broker.assert_called_once_with(url=VALID_TASKIQ_BROKER_URL)


@patch("infra.taskiq.broker.ListQueueBroker")
def test_create_taskiq_broker_accepts_optional_settings(
    mock_list_queue_broker: MagicMock,
) -> None:
    mock_list_queue_broker.return_value = MagicMock(spec=ListQueueBroker)

    create_taskiq_broker(_make_settings(taskiq_broker_url=CUSTOM_TASKIQ_BROKER_URL))

    mock_list_queue_broker.assert_called_once_with(url=CUSTOM_TASKIQ_BROKER_URL)


@patch("infra.taskiq.broker.load_settings")
@patch("infra.taskiq.broker.ListQueueBroker")
def test_create_taskiq_broker_uses_load_settings_by_default(
    mock_list_queue_broker: MagicMock,
    mock_load_settings: MagicMock,
) -> None:
    mock_list_queue_broker.return_value = MagicMock(spec=ListQueueBroker)
    mock_load_settings.return_value = _make_settings(
        taskiq_broker_url=CUSTOM_TASKIQ_BROKER_URL
    )

    create_taskiq_broker()

    mock_load_settings.assert_called_once_with()
    mock_list_queue_broker.assert_called_once_with(url=CUSTOM_TASKIQ_BROKER_URL)
