from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from starlette.responses import StreamingResponse

from modules.media.application.queries.get_media_query import GetMediaQuery
from modules.media.application.use_cases.get_public_media_use_case import (
    GetPublicMediaUseCase,
)
from modules.media.presentation.public.dependencies.public_media_dependencies import (
    get_get_public_media_use_case,
)

router = APIRouter(prefix="/public/media", tags=["public-media"])


@router.get("/{media_id}")
async def get_public_media(
    media_id: UUID,
    get_media_use_case: Annotated[
        GetPublicMediaUseCase,
        Depends(get_get_public_media_use_case),
    ],
) -> StreamingResponse:
    result = await get_media_use_case.execute(GetMediaQuery(media_id=media_id))

    return StreamingResponse(
        result.storage_object.content,
        media_type=result.mime_type,
        headers={
            "Content-Disposition": (f'inline; filename="{result.filename}"'),
        },
    )
