from fastapi import Request
from fastapi.responses import JSONResponse

from modules.services.application.exceptions.service_application_errors import (
    InvalidServiceOperationError,
    ServiceApplicationError,
    ServiceNotFoundError,
)
from modules.services.domain.exceptions.service_errors import DuplicateServiceSlugError


def register_service_exception_handlers(app) -> None:
    @app.exception_handler(ServiceNotFoundError)
    async def handle_service_not_found(
        _request: Request,
        exc: ServiceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(InvalidServiceOperationError)
    async def handle_invalid_service_operation(
        _request: Request,
        exc: InvalidServiceOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(DuplicateServiceSlugError)
    async def handle_duplicate_service_slug(
        _request: Request,
        exc: DuplicateServiceSlugError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(ServiceApplicationError)
    async def handle_service_application_error(
        _request: Request,
        exc: ServiceApplicationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
