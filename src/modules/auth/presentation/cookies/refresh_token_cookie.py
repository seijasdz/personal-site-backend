from fastapi import Response

from core.config import Settings
from core.config.auth_cookie import resolve_auth_refresh_token_cookie_secure


class RefreshTokenCookie:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @property
    def name(self) -> str:
        return self._settings.auth_refresh_token_cookie_name

    def _secure(self) -> bool:
        return resolve_auth_refresh_token_cookie_secure(
            app_env=self._settings.app_env,
            configured=self._settings.auth_refresh_token_cookie_secure,
        )

    def set(self, response: Response, refresh_token: str) -> None:
        response.set_cookie(
            key=self.name,
            value=refresh_token,
            max_age=self._settings.jwt_refresh_token_ttl_seconds,
            httponly=True,
            secure=self._secure(),
            samesite=self._settings.auth_refresh_token_cookie_samesite,
            path=self._settings.auth_refresh_token_cookie_path,
            domain=self._settings.auth_refresh_token_cookie_domain,
        )

    def clear(self, response: Response) -> None:
        response.set_cookie(
            key=self.name,
            value="",
            max_age=0,
            httponly=True,
            secure=self._secure(),
            samesite=self._settings.auth_refresh_token_cookie_samesite,
            path=self._settings.auth_refresh_token_cookie_path,
            domain=self._settings.auth_refresh_token_cookie_domain,
        )
