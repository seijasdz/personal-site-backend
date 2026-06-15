from fastapi import Request
from fastapi.responses import JSONResponse

from modules.ai.application.exceptions.ai_showcase_application_errors import (  # noqa: E501
    AiShowcaseApplicationError,
    AiShowcaseEntryNotFoundError,
    InvalidAiShowcaseEntryOperationError,
    MediaReferenceNotFoundError,
    RelatedAiShowcaseEntryReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.ai.domain.exceptions.ai_showcase_errors import (
    DuplicateAiShowcaseEntrySlugError,
    DuplicateAiShowcaseTechnologyError,
    DuplicateRelatedAiShowcaseEntryError,
    SelfRelatedAiShowcaseEntryError,
)


def register_ai_showcase_exception_handlers(app) -> None:
    @app.exception_handler(AiShowcaseEntryNotFoundError)
    async def handle_ai_showcase_entry_not_found(
        _request: Request,
        exc: AiShowcaseEntryNotFoundError,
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

    @app.exception_handler(RelatedAiShowcaseEntryReferenceNotFoundError)
    async def handle_related_entry_reference_not_found(
        _request: Request,
        exc: RelatedAiShowcaseEntryReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(InvalidAiShowcaseEntryOperationError)
    async def handle_invalid_ai_showcase_entry_operation(
        _request: Request,
        exc: InvalidAiShowcaseEntryOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(DuplicateAiShowcaseEntrySlugError)
    async def handle_duplicate_ai_showcase_entry_slug(
        _request: Request,
        exc: DuplicateAiShowcaseEntrySlugError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateAiShowcaseTechnologyError)
    async def handle_duplicate_ai_showcase_technology(
        _request: Request,
        exc: DuplicateAiShowcaseTechnologyError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateRelatedAiShowcaseEntryError)
    async def handle_duplicate_related_ai_showcase_entry(
        _request: Request,
        exc: DuplicateRelatedAiShowcaseEntryError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(SelfRelatedAiShowcaseEntryError)
    async def handle_self_related_ai_showcase_entry(
        _request: Request,
        exc: SelfRelatedAiShowcaseEntryError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(AiShowcaseApplicationError)
    async def handle_ai_showcase_application_error(
        _request: Request,
        exc: AiShowcaseApplicationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
