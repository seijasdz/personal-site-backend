from urllib.parse import urlparse

ALLOWED_ORIGIN_SCHEMES = frozenset({"http", "https"})


def parse_allowed_origins(value: object) -> list[str]:
    if value is None:
        raise ValueError("CORS_ALLOWED_ORIGINS must not be empty")

    if isinstance(value, list):
        raw_origins = [str(item).strip() for item in value]
    else:
        raw_value = str(value).strip()
        if not raw_value:
            raise ValueError("CORS_ALLOWED_ORIGINS must not be empty")
        raw_origins = [part.strip() for part in raw_value.split(",")]

    origins = [origin for origin in raw_origins if origin]
    if not origins:
        raise ValueError("CORS_ALLOWED_ORIGINS must not be empty")

    for origin in origins:
        validate_allowed_origin(origin)

    return origins


def validate_allowed_origin(origin: str) -> None:
    parsed = urlparse(origin)

    if parsed.scheme not in ALLOWED_ORIGIN_SCHEMES:
        raise ValueError("CORS_ALLOWED_ORIGINS entries must use http or https scheme")

    if not parsed.netloc:
        raise ValueError("CORS_ALLOWED_ORIGINS entries must include a host")

    if parsed.path not in {"", "/"}:
        raise ValueError("CORS_ALLOWED_ORIGINS entries must not include a path")

    if parsed.query or parsed.fragment:
        raise ValueError(
            "CORS_ALLOWED_ORIGINS entries must not include query or fragment components"
        )
