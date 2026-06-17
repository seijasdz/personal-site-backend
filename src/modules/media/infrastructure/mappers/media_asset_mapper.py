from modules.media.domain.entities.media_asset import MediaAsset
from modules.media.infrastructure.database.media_asset_model import MediaAssetModel


class MediaAssetMapper:
    @staticmethod
    def to_domain(model: MediaAssetModel) -> MediaAsset:
        return MediaAsset(
            id=model.id,
            storage_path=model.storage_path,
            filename=model.filename,
            mime_type=model.mime_type,
            size=model.size,
            width=model.width,
            height=model.height,
            checksum=model.checksum,
            metadata=model.metadata_,
            alt_text=model.alt_text,
            publication_status=model.publication_status,
            created_at=model.created_at,
            updated_at=model.updated_at,
            deleted_at=model.deleted_at,
        )

    @staticmethod
    def to_model(entity: MediaAsset) -> MediaAssetModel:
        return MediaAssetModel(
            id=entity.id,
            storage_path=entity.storage_path,
            filename=entity.filename,
            mime_type=entity.mime_type,
            size=entity.size,
            width=entity.width,
            height=entity.height,
            checksum=entity.checksum,
            metadata_=entity.metadata,
            alt_text=entity.alt_text,
            publication_status=entity.publication_status,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            deleted_at=entity.deleted_at,
        )

    @staticmethod
    def update_model(model: MediaAssetModel, entity: MediaAsset) -> None:
        model.storage_path = entity.storage_path
        model.filename = entity.filename
        model.mime_type = entity.mime_type
        model.size = entity.size
        model.width = entity.width
        model.height = entity.height
        model.checksum = entity.checksum
        model.metadata_ = entity.metadata
        model.alt_text = entity.alt_text
        model.publication_status = entity.publication_status
        model.created_at = entity.created_at
        model.updated_at = entity.updated_at
        model.deleted_at = entity.deleted_at
