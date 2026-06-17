from typing import Literal

AuthRefreshTokenCookieSameSite = Literal["lax", "strict", "none"]


def normalize_auth_refresh_token_cookie_samesite(
    value: object,
) -> AuthRefreshTokenCookieSameSite:
    if value is None:
        return "lax"
    normalized = str(value).strip().lower()
    if normalized not in {"lax", "strict", "none"}:
        raise ValueError(
            "AUTH_REFRESH_TOKEN_COOKIE_SAMESITE must be one of: lax, strict, none."
        )
    return normalized  # type: ignore[return-value]


def resolve_auth_refresh_token_cookie_secure(
    *,
    app_env: object,
    configured: bool | None,
) -> bool:
    if configured is not None:
        return configured
    environment_name = getattr(app_env, "value", str(app_env))
    return environment_name in {"staging", "production"}
