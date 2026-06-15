from fastapi import Request
from fastapi.responses import JSONResponse

from modules.architecture.application.exceptions.architecture_application_errors import (  # noqa: E501
    ArchitectureApplicationError,
    ArchitectureEntryNotFoundError,
    InvalidArchitectureEntryOperationError,
    MediaReferenceNotFoundError,
    RelatedArchitectureEntryReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.architecture.domain.exceptions.architecture_errors import (
    DuplicateArchitectureEntrySlugError,
    DuplicateArchitectureTechnologyError,
    DuplicateRelatedArchitectureEntryError,
    SelfRelatedArchitectureEntryError,
)


def register_architecture_exception_handlers(app) -> None:
    @app.exception_handler(ArchitectureEntryNotFoundError)
    async def handle_architecture_entry_not_found(
        _request: Request,
        exc: ArchitectureEntryNotFoundError,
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

    @app.exception_handler(RelatedArchitectureEntryReferenceNotFoundError)
    async def handle_related_entry_reference_not_found(
        _request: Request,
        exc: RelatedArchitectureEntryReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(InvalidArchitectureEntryOperationError)
    async def handle_invalid_architecture_entry_operation(
        _request: Request,
        exc: InvalidArchitectureEntryOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(DuplicateArchitectureEntrySlugError)
    async def handle_duplicate_architecture_entry_slug(
        _request: Request,
        exc: DuplicateArchitectureEntrySlugError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateArchitectureTechnologyError)
    async def handle_duplicate_architecture_technology(
        _request: Request,
        exc: DuplicateArchitectureTechnologyError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateRelatedArchitectureEntryError)
    async def handle_duplicate_related_architecture_entry(
        _request: Request,
        exc: DuplicateRelatedArchitectureEntryError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(SelfRelatedArchitectureEntryError)
    async def handle_self_related_architecture_entry(
        _request: Request,
        exc: SelfRelatedArchitectureEntryError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(ArchitectureApplicationError)
    async def handle_architecture_application_error(
        _request: Request,
        exc: ArchitectureApplicationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
