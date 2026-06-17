from typing import Any

from fastapi import HTTPException, UploadFile, status

from modules.media.application.commands.upload_media_command import UploadMediaCommand
from modules.media.application.dto.media_asset_list_results import MediaAssetListResult
from modules.media.application.dto.media_asset_result import MediaAssetResult
from modules.media.application.dto.upload_media_result import UploadMediaResult
from modules.media.presentation.responses.media_responses import (
    MediaAssetResponse,
    MediaListItemResponse,
    MediaListResponse,
    UploadMediaResponse,
)


class MediaPresentationMapper:
    @staticmethod
    async def to_upload_media_command(
        *,
        file: UploadFile,
        alt_text: str | None = None,
        width: int | None = None,
        height: int | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> UploadMediaCommand:
        content = await file.read()
        filename = (file.filename or "").strip()
        mime_type = (file.content_type or "").strip()

        if not content:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Upload file must not be empty.",
            )
        if not filename:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Upload filename must not be empty.",
            )
        if not mime_type:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Upload mime type must not be empty.",
            )

        return UploadMediaCommand(
            content=content,
            filename=filename,
            mime_type=mime_type,
            width=width,
            height=height,
            alt_text=alt_text,
            metadata=metadata,
        )

    @staticmethod
    def to_upload_media_response(result: UploadMediaResult) -> UploadMediaResponse:
        return UploadMediaResponse(
            media_id=result.media_id,
            storage_path=result.storage_path,
            filename=result.filename,
            mime_type=result.mime_type,
            size=result.size,
            checksum=result.checksum,
            created_at=result.created_at,
        )

    @staticmethod
    def to_media_asset_response(result: MediaAssetResult) -> MediaAssetResponse:
        return MediaAssetResponse(
            media_id=result.media_id,
            filename=result.filename,
            mime_type=result.mime_type,
            size=result.size,
            width=result.width,
            height=result.height,
            alt_text=result.alt_text,
            publication_status=result.publication_status,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_list_response(result: MediaAssetListResult) -> MediaListResponse:
        return MediaListResponse(
            items=[
                MediaListItemResponse(
                    media_id=item.media_id,
                    filename=item.filename,
                    mime_type=item.mime_type,
                    size=item.size,
                    width=item.width,
                    height=item.height,
                    alt_text=item.alt_text,
                    publication_status=item.publication_status,
                    created_at=item.created_at,
                )
                for item in result.items
            ],
            page=result.page,
            page_size=result.page_size,
            total=result.total,
            pages=result.pages,
        )
