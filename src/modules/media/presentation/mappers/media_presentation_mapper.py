import json

from fastapi import HTTPException, UploadFile, status

from modules.media.application.commands.upload_media_command import UploadMediaCommand
from modules.media.application.dto.upload_media_result import UploadMediaResult
from modules.media.presentation.responses.media_responses import UploadMediaResponse


class MediaPresentationMapper:
    @staticmethod
    async def to_upload_media_command(
        *,
        file: UploadFile,
        alt_text: str | None = None,
        width: int | None = None,
        height: int | None = None,
        metadata_json: str | None = None,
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

        metadata = MediaPresentationMapper._parse_metadata(metadata_json)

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
    def _parse_metadata(metadata_json: str | None) -> dict | None:
        if metadata_json is None or not metadata_json.strip():
            return None

        try:
            parsed = json.loads(metadata_json)
        except json.JSONDecodeError as error:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Upload metadata must be valid JSON.",
            ) from error

        if not isinstance(parsed, dict):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Upload metadata must be a JSON object.",
            )

        return parsed
