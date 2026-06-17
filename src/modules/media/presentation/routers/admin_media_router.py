from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Form, Query, UploadFile, status
from starlette.responses import StreamingResponse

from modules.auth.presentation.models.current_user import CurrentUser
from modules.media.application.commands.media_lifecycle_commands import (
    ArchiveMediaCommand,
    PublishMediaCommand,
)
from modules.media.application.queries.get_media_query import GetMediaQuery
from modules.media.application.queries.list_media_assets_query import (
    ListMediaAssetsQuery,
)
from modules.media.application.use_cases.get_media_use_case import GetMediaUseCase
from modules.media.application.use_cases.list_media_assets_use_case import (
    ListMediaAssetsUseCase,
)
from modules.media.application.use_cases.media_lifecycle_use_cases import (
    ArchiveMediaUseCase,
    PublishMediaUseCase,
)
from modules.media.application.use_cases.upload_media_use_case import UploadMediaUseCase
from modules.media.presentation.dependencies.authorization import require_media_access
from modules.media.presentation.dependencies.media_dependencies import (
    get_archive_media_use_case,
    get_get_media_use_case,
    get_list_media_assets_use_case,
    get_publish_media_use_case,
    get_upload_media_use_case,
)
from modules.media.presentation.mappers.media_presentation_mapper import (
    MediaPresentationMapper,
)
from modules.media.presentation.responses.media_responses import (
    MediaAssetResponse,
    MediaListResponse,
    UploadMediaResponse,
)
from shared.presentation.json_form import OptionalJsonObjectForm

router = APIRouter(prefix="/admin/media", tags=["admin-media"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=UploadMediaResponse,
)
async def upload_media(
    _current_user: Annotated[CurrentUser, Depends(require_media_access)],
    upload_use_case: Annotated[UploadMediaUseCase, Depends(get_upload_media_use_case)],
    file: UploadFile,
    alt_text: Annotated[str | None, Form()] = None,
    width: Annotated[int | None, Form()] = None,
    height: Annotated[int | None, Form()] = None,
    metadata: Annotated[
        OptionalJsonObjectForm,
        Form(
            description=(
                "Optional metadata as a JSON object string. "
                'Example: {"source": "admin", "variant": "original"}'
            ),
            json_schema_extra={"example": '{"source": "admin"}'},
        ),
    ] = None,
) -> UploadMediaResponse:
    command = await MediaPresentationMapper.to_upload_media_command(
        file=file,
        alt_text=alt_text,
        width=width,
        height=height,
        metadata=metadata,
    )
    result = await upload_use_case.execute(command)
    return MediaPresentationMapper.to_upload_media_response(result)


@router.get("", response_model=MediaListResponse)
async def list_media_assets(
    _current_user: Annotated[CurrentUser, Depends(require_media_access)],
    use_case: Annotated[
        ListMediaAssetsUseCase,
        Depends(get_list_media_assets_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> MediaListResponse:
    result = await use_case.execute(
        ListMediaAssetsQuery(page=page, page_size=page_size)
    )
    return MediaPresentationMapper.to_list_response(result)


@router.get("/{media_id}")
async def get_media(
    media_id: UUID,
    _current_user: Annotated[CurrentUser, Depends(require_media_access)],
    get_media_use_case: Annotated[GetMediaUseCase, Depends(get_get_media_use_case)],
) -> StreamingResponse:
    result = await get_media_use_case.execute(GetMediaQuery(media_id=media_id))

    return StreamingResponse(
        result.storage_object.content,
        media_type=result.mime_type,
        headers={
            "Content-Disposition": (f'inline; filename="{result.filename}"'),
        },
    )


@router.post("/{media_id}/publish", response_model=MediaAssetResponse)
async def publish_media(
    media_id: UUID,
    _current_user: Annotated[CurrentUser, Depends(require_media_access)],
    use_case: Annotated[PublishMediaUseCase, Depends(get_publish_media_use_case)],
) -> MediaAssetResponse:
    result = await use_case.execute(PublishMediaCommand(media_id=media_id))
    return MediaPresentationMapper.to_media_asset_response(result)


@router.post("/{media_id}/archive", response_model=MediaAssetResponse)
async def archive_media(
    media_id: UUID,
    _current_user: Annotated[CurrentUser, Depends(require_media_access)],
    use_case: Annotated[ArchiveMediaUseCase, Depends(get_archive_media_use_case)],
) -> MediaAssetResponse:
    result = await use_case.execute(ArchiveMediaCommand(media_id=media_id))
    return MediaPresentationMapper.to_media_asset_response(result)
