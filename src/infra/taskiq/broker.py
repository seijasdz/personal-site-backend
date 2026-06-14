from taskiq_redis import ListQueueBroker

from core.config import Settings, load_settings


def create_taskiq_broker(settings: Settings | None = None) -> ListQueueBroker:
    resolved_settings = settings or load_settings()
    broker_url = resolved_settings.taskiq_broker_url.get_secret_value()
    return ListQueueBroker(url=broker_url)
