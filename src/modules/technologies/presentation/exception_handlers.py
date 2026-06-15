from fastapi import Request
from fastapi.responses import JSONResponse

from modules.technologies.application.exceptions.technology_application_errors import (
    InvalidTechnologyOperationError,
    MediaReferenceNotFoundError,
    TechnologyApplicationError,
    TechnologyNotFoundError,
)
from modules.technologies.domain.exceptions.technology_errors import (
    DuplicateTechnologyNameError,
    DuplicateTechnologySlugError,
)


def register_technology_exception_handlers(app) -> None:
    @app.exception_handler(TechnologyNotFoundError)
    async def handle_technology_not_found(
        _request: Request,
        exc: TechnologyNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(MediaReferenceNotFoundError)
    async def handle_media_reference_not_found(
        _request: Request,
        exc: MediaReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(InvalidTechnologyOperationError)
    async def handle_invalid_technology_operation(
        _request: Request,
        exc: InvalidTechnologyOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(DuplicateTechnologySlugError)
    async def handle_duplicate_technology_slug(
        _request: Request,
        exc: DuplicateTechnologySlugError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateTechnologyNameError)
    async def handle_duplicate_technology_name(
        _request: Request,
        exc: DuplicateTechnologyNameError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(TechnologyApplicationError)
    async def handle_technology_application_error(
        _request: Request,
        exc: TechnologyApplicationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
