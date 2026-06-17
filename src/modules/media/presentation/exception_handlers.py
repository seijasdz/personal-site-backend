from fastapi import Request
from fastapi.responses import JSONResponse

from core.storage.exceptions import StorageError
from modules.media.application.exceptions.media_application_errors import (
    DuplicateMediaError,
    InvalidMediaOperationError,
    MediaNotFoundError,
    MediaUploadError,
)

_MEDIA_UPLOAD_VALIDATION_MESSAGES = frozenset(
    {
        "Upload content must not be empty.",
        "Upload filename must not be empty.",
        "Upload mime type must not be empty.",
    }
)


def register_media_exception_handlers(app) -> None:
    @app.exception_handler(MediaNotFoundError)
    async def handle_media_not_found(
        _request: Request,
        exc: MediaNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)},
        )

    @app.exception_handler(DuplicateMediaError)
    async def handle_duplicate_media(
        _request: Request,
        exc: DuplicateMediaError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)},
        )

    @app.exception_handler(InvalidMediaOperationError)
    async def handle_invalid_media_operation(
        _request: Request,
        exc: InvalidMediaOperationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"detail": str(exc)},
        )

    @app.exception_handler(MediaUploadError)
    async def handle_media_upload_error(
        _request: Request,
        exc: MediaUploadError,
    ) -> JSONResponse:
        status_code = 422 if str(exc) in _MEDIA_UPLOAD_VALIDATION_MESSAGES else 500
        return JSONResponse(
            status_code=status_code,
            content={"detail": str(exc)},
        )

    @app.exception_handler(StorageError)
    async def handle_storage_error(
        _request: Request,
        exc: StorageError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=502,
            content={"detail": str(exc)},
        )
