from tests.helpers.settings import make_test_settings

from modules.auth.presentation.cookies.refresh_token_cookie import RefreshTokenCookie


class FakeResponse:
    def __init__(self) -> None:
        self.cookies: list[dict[str, object]] = []

    def set_cookie(
        self,
        *,
        key: str,
        value: str,
        max_age: int | None = None,
        httponly: bool = False,
        secure: bool = False,
        samesite: str | None = None,
        path: str = "/",
        domain: str | None = None,
    ) -> None:
        self.cookies.append(
            {
                "key": key,
                "value": value,
                "max_age": max_age,
                "httponly": httponly,
                "secure": secure,
                "samesite": samesite,
                "path": path,
                "domain": domain,
            }
        )


def test_refresh_token_cookie_set_uses_settings() -> None:
    settings = make_test_settings(
        auth_refresh_token_cookie_name="refresh_token",
        auth_refresh_token_cookie_path="/",
        auth_refresh_token_cookie_samesite="lax",
        auth_refresh_token_cookie_secure=False,
        jwt_refresh_token_ttl_seconds=3600,
    )
    response = FakeResponse()
    cookie = RefreshTokenCookie(settings)

    cookie.set(response, "opaque-token")

    assert len(response.cookies) == 1
    assert response.cookies[0] == {
        "key": "refresh_token",
        "value": "opaque-token",
        "max_age": 3600,
        "httponly": True,
        "secure": False,
        "samesite": "lax",
        "path": "/",
        "domain": None,
    }


def test_refresh_token_cookie_clear_invalidates_cookie() -> None:
    settings = make_test_settings(auth_refresh_token_cookie_secure=False)
    response = FakeResponse()
    cookie = RefreshTokenCookie(settings)

    cookie.clear(response)

    assert response.cookies[0]["key"] == "refresh_token"
    assert response.cookies[0]["value"] == ""
    assert response.cookies[0]["max_age"] == 0
    assert response.cookies[0]["httponly"] is True
