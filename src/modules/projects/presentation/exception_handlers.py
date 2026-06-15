from fastapi import Request
from fastapi.responses import JSONResponse

from modules.projects.application.exceptions.project_application_errors import (
    InvalidProjectOperationError,
    MediaReferenceNotFoundError,
    ProjectApplicationError,
    ProjectNotFoundError,
    RelatedProjectReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.projects.domain.exceptions.project_errors import (
    DuplicateProjectSlugError,
    DuplicateProjectTechnologyError,
    DuplicateRelatedProjectError,
    SelfRelatedProjectError,
)


def register_project_exception_handlers(app) -> None:
    @app.exception_handler(ProjectNotFoundError)
    async def handle_project_not_found(
        _request: Request,
        exc: ProjectNotFoundError,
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

    @app.exception_handler(RelatedProjectReferenceNotFoundError)
    async def handle_related_project_reference_not_found(
        _request: Request,
        exc: RelatedProjectReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(InvalidProjectOperationError)
    async def handle_invalid_project_operation(
        _request: Request,
        exc: InvalidProjectOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(DuplicateProjectSlugError)
    async def handle_duplicate_project_slug(
        _request: Request,
        exc: DuplicateProjectSlugError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateProjectTechnologyError)
    async def handle_duplicate_project_technology(
        _request: Request,
        exc: DuplicateProjectTechnologyError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateRelatedProjectError)
    async def handle_duplicate_related_project(
        _request: Request,
        exc: DuplicateRelatedProjectError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(SelfRelatedProjectError)
    async def handle_self_related_project(
        _request: Request,
        exc: SelfRelatedProjectError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(ProjectApplicationError)
    async def handle_project_application_error(
        _request: Request,
        exc: ProjectApplicationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
