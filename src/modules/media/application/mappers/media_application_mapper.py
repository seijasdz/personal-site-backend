from modules.media.application.dto.media_asset_list_results import (
    MediaAssetListItemResult,
    MediaAssetListResult,
)
from modules.media.application.dto.media_asset_result import MediaAssetResult
from modules.media.domain.entities.media_asset import MediaAsset


class MediaApplicationMapper:
    @staticmethod
    def to_media_asset_result(media_asset: MediaAsset) -> MediaAssetResult:
        return MediaAssetResult(
            media_id=media_asset.id,
            filename=media_asset.filename,
            mime_type=media_asset.mime_type,
            size=media_asset.size,
            width=media_asset.width,
            height=media_asset.height,
            alt_text=media_asset.alt_text,
            publication_status=media_asset.publication_status,
            created_at=media_asset.created_at,
            updated_at=media_asset.updated_at,
        )

    @staticmethod
    def to_list_item_result(media_asset: MediaAsset) -> MediaAssetListItemResult:
        return MediaAssetListItemResult(
            media_id=media_asset.id,
            filename=media_asset.filename,
            mime_type=media_asset.mime_type,
            size=media_asset.size,
            width=media_asset.width,
            height=media_asset.height,
            alt_text=media_asset.alt_text,
            publication_status=media_asset.publication_status,
            created_at=media_asset.created_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[MediaAsset],
        page: int,
        page_size: int,
        total: int,
    ) -> MediaAssetListResult:
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return MediaAssetListResult(
            items=[
                MediaApplicationMapper.to_list_item_result(item) for item in items
            ],
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )
