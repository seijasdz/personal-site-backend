from pydantic import SecretStr
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

_ASYNC_POSTGRESQL_DRIVER = "postgresql+asyncpg"
_STANDARD_POSTGRESQL_DRIVERS = frozenset({"postgres", "postgresql"})
_POSTGRESQL_BACKENDS = frozenset({"postgres", "postgresql"})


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
        parsed = make_url(url_value.strip())
    except ArgumentError as exc:
        raise ValueError("DATABASE_URL must be a valid SQLAlchemy URL") from exc

    if parsed.get_backend_name() not in _POSTGRESQL_BACKENDS:
        raise ValueError("DATABASE_URL must use PostgreSQL")

    drivername = parsed.drivername
    if drivername in _STANDARD_POSTGRESQL_DRIVERS:
        return parsed.set(drivername=_ASYNC_POSTGRESQL_DRIVER).render_as_string(
            hide_password=False,
        )

    if drivername == _ASYNC_POSTGRESQL_DRIVER:
        return url_value.strip()

    raise ValueError(
        "DATABASE_URL must use the asyncpg driver (postgresql+asyncpg://) "
        "or a standard PostgreSQL URL (postgres:// or postgresql://)."
    )
