from fastapi import Request
from fastapi.responses import JSONResponse

from core.security.exceptions import SecurityError
from modules.auth.application.exceptions.authentication_errors import (
    AuthenticationError,
)
from modules.auth.application.exceptions.authorization_errors import (
    AuthorizationDeniedError,
)


def register_auth_exception_handlers(app) -> None:
    @app.exception_handler(AuthenticationError)
    async def handle_authentication_error(
        _request: Request,
        exc: AuthenticationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=401,
            content={"detail": str(exc)},
        )

    @app.exception_handler(SecurityError)
    async def handle_security_error(
        _request: Request,
        exc: SecurityError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=401,
            content={"detail": str(exc)},
        )

    @app.exception_handler(AuthorizationDeniedError)
    async def handle_authorization_denied_error(
        _request: Request,
        exc: AuthorizationDeniedError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=403,
            content={"detail": str(exc)},
        )
