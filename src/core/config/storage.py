import re
from urllib.parse import urlparse

from pydantic import SecretStr

ALLOWED_STORAGE_SCHEMES = frozenset({"http", "https"})
_BUCKET_NAME_PATTERN = re.compile(r"^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$")


def validate_storage_endpoint(value: object) -> str:
    if value is None:
        raise ValueError("STORAGE_ENDPOINT must not be empty")

    if isinstance(value, SecretStr):
        endpoint_value = value.get_secret_value()
    else:
        endpoint_value = str(value)

    if not endpoint_value.strip():
        raise ValueError("STORAGE_ENDPOINT must not be empty")

    parsed = urlparse(endpoint_value.strip())

    if parsed.scheme not in ALLOWED_STORAGE_SCHEMES:
        raise ValueError("STORAGE_ENDPOINT must use http or https scheme")

    if not parsed.netloc:
        raise ValueError("STORAGE_ENDPOINT must include a host")

    return endpoint_value.strip().rstrip("/")


def validate_storage_bucket(value: object) -> str:
    if value is None:
        raise ValueError("STORAGE_BUCKET must not be empty")

    bucket_value = str(value).strip().lower()

    if not bucket_value:
        raise ValueError("STORAGE_BUCKET must not be empty")

    if len(bucket_value) < 3 or len(bucket_value) > 63:
        raise ValueError("STORAGE_BUCKET must be between 3 and 63 characters")

    if not _BUCKET_NAME_PATTERN.fullmatch(bucket_value):
        raise ValueError("STORAGE_BUCKET contains invalid characters")

    return bucket_value


def validate_storage_access_key(value: object) -> str:
    if value is None:
        raise ValueError("STORAGE_ACCESS_KEY must not be empty")

    if isinstance(value, SecretStr):
        access_key = value.get_secret_value()
    else:
        access_key = str(value)

    if not access_key.strip():
        raise ValueError("STORAGE_ACCESS_KEY must not be empty")

    return access_key.strip()


def validate_storage_secret_key(value: object) -> SecretStr:
    if value is None:
        raise ValueError("STORAGE_SECRET_KEY must not be empty")

    if isinstance(value, SecretStr):
        secret_key = value.get_secret_value()
    else:
        secret_key = str(value)

    if not secret_key.strip():
        raise ValueError("STORAGE_SECRET_KEY must not be empty")

    return SecretStr(secret_key.strip())
