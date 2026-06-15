from fastapi import Request
from fastapi.responses import JSONResponse

from modules.experience.application.exceptions.experience_application_errors import (
    ExperienceApplicationError,
    ExperienceNotFoundError,
    InvalidExperienceOperationError,
    MediaReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.experience.domain.exceptions.experience_errors import (
    DuplicateExperienceTechnologyError,
)


def register_experience_exception_handlers(app) -> None:
    @app.exception_handler(ExperienceNotFoundError)
    async def handle_experience_not_found(
        _request: Request,
        exc: ExperienceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(MediaReferenceNotFoundError)
    async def handle_media_reference_not_found(
        _request: Request,
        exc: MediaReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(TechnologyReferenceNotFoundError)
    async def handle_technology_reference_not_found(
        _request: Request,
        exc: TechnologyReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(InvalidExperienceOperationError)
    async def handle_invalid_experience_operation(
        _request: Request,
        exc: InvalidExperienceOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(DuplicateExperienceTechnologyError)
    async def handle_duplicate_experience_technology(
        _request: Request,
        exc: DuplicateExperienceTechnologyError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(ExperienceApplicationError)
    async def handle_experience_application_error(
        _request: Request,
        exc: ExperienceApplicationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
