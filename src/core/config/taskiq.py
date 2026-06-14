from urllib.parse import urlparse

from pydantic import SecretStr

ALLOWED_TASKIQ_BROKER_SCHEMES = frozenset({"redis", "rediss"})


def validate_taskiq_broker_url(value: object) -> str:
    if value is None:
        raise ValueError("TASKIQ_BROKER_URL must not be empty")

    if isinstance(value, SecretStr):
        url_value = value.get_secret_value()
    else:
        url_value = str(value)

    if not url_value.strip():
        raise ValueError("TASKIQ_BROKER_URL must not be empty")

    parsed = urlparse(url_value)

    if parsed.scheme not in ALLOWED_TASKIQ_BROKER_SCHEMES:
        raise ValueError("TASKIQ_BROKER_URL must use redis or rediss scheme")

    if not parsed.hostname:
        raise ValueError("TASKIQ_BROKER_URL must include a host")

    return url_value
