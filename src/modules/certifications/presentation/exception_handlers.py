from fastapi import Request
from fastapi.responses import JSONResponse

from modules.certifications.application.exceptions.certification_application_errors import (  # noqa: E501
    CertificationApplicationError,
    CertificationNotFoundError,
    InvalidCertificationOperationError,
    MediaReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.certifications.domain.exceptions.certification_errors import (
    DuplicateCertificationSlugError,
    DuplicateCertificationTechnologyError,
)


def register_certification_exception_handlers(app) -> None:
    @app.exception_handler(CertificationNotFoundError)
    async def handle_certification_not_found(
        _request: Request,
        exc: CertificationNotFoundError,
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

    @app.exception_handler(InvalidCertificationOperationError)
    async def handle_invalid_certification_operation(
        _request: Request,
        exc: InvalidCertificationOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(DuplicateCertificationSlugError)
    async def handle_duplicate_certification_slug(
        _request: Request,
        exc: DuplicateCertificationSlugError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateCertificationTechnologyError)
    async def handle_duplicate_certification_technology(
        _request: Request,
        exc: DuplicateCertificationTechnologyError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(CertificationApplicationError)
    async def handle_certification_application_error(
        _request: Request,
        exc: CertificationApplicationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
