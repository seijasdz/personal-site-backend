import pytest

from core.config.auth_cookie import resolve_auth_refresh_token_cookie_secure
from core.config.environment import Environment
from tests.helpers.settings import make_test_settings


def test_auth_refresh_token_cookie_secure_defaults_false_for_local() -> None:
    settings = make_test_settings(app_env=Environment.LOCAL)

    assert (
        resolve_auth_refresh_token_cookie_secure(
            app_env=settings.app_env,
            configured=settings.auth_refresh_token_cookie_secure,
        )
        is False
    )


def test_auth_refresh_token_cookie_secure_defaults_true_for_production() -> None:
    settings = make_test_settings(app_env=Environment.PRODUCTION, debug=False)

    assert (
        resolve_auth_refresh_token_cookie_secure(
            app_env=settings.app_env,
            configured=settings.auth_refresh_token_cookie_secure,
        )
        is True
    )


def test_auth_refresh_token_cookie_secure_can_be_overridden() -> None:
    settings = make_test_settings(
        app_env=Environment.PRODUCTION,
        debug=False,
        auth_refresh_token_cookie_secure=False,
    )

    assert settings.auth_refresh_token_cookie_secure is False


def test_auth_refresh_token_cookie_samesite_none_requires_secure() -> None:
    with pytest.raises(ValueError, match="SameSite is none"):
        make_test_settings(
            app_env=Environment.LOCAL,
            auth_refresh_token_cookie_samesite="none",
            auth_refresh_token_cookie_secure=False,
        )


def test_auth_refresh_token_cookie_path_must_start_with_slash() -> None:
    with pytest.raises(ValueError, match="AUTH_REFRESH_TOKEN_COOKIE_PATH"):
        make_test_settings(auth_refresh_token_cookie_path="api/v1/auth")
