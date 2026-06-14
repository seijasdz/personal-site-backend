from pydantic import SecretStr
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


def validate_database_url(value: object) -> str:
    if value is None:
        raise ValueError("DATABASE_URL must not be empty")

    if isinstance(value, SecretStr):
        url_value = value.get_secret_value()
    else:
        url_value = str(value)

    if not url_value.strip():
        raise ValueError("DATABASE_URL must not be empty")

    try:
        parsed = make_url(url_value)
    except ArgumentError as exc:
        raise ValueError("DATABASE_URL must be a valid SQLAlchemy URL") from exc

    if parsed.get_backend_name() != "postgresql":
        raise ValueError("DATABASE_URL must use PostgreSQL")

    return url_value
