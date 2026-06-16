from fastapi import Request
from fastapi.responses import JSONResponse

from modules.search.application.exceptions.search_application_errors import (
    InvalidSearchQueryError,
    SearchApplicationError,
)


def register_search_exception_handlers(app) -> None:
    @app.exception_handler(InvalidSearchQueryError)
    async def handle_invalid_search_query(
        _request: Request,
        exc: InvalidSearchQueryError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(SearchApplicationError)
    async def handle_search_application_error(
        _request: Request,
        exc: SearchApplicationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
