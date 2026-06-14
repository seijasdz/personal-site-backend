from urllib.parse import urlparse

from pydantic import SecretStr

ALLOWED_REDIS_SCHEMES = frozenset({"redis", "rediss"})


def validate_redis_url(value: object) -> str:
    if value is None:
        raise ValueError("REDIS_URL must not be empty")

    if isinstance(value, SecretStr):
        url_value = value.get_secret_value()
    else:
        url_value = str(value)

    if not url_value.strip():
        raise ValueError("REDIS_URL must not be empty")

    parsed = urlparse(url_value)

    if parsed.scheme not in ALLOWED_REDIS_SCHEMES:
        raise ValueError("REDIS_URL must use redis or rediss scheme")

    if not parsed.hostname:
        raise ValueError("REDIS_URL must include a host")

    return url_value
