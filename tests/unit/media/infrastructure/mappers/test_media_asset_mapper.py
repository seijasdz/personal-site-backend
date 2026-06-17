from datetime import UTC, datetime

from tests.unit.media.conftest import MediaAssetFactory

from modules.media.infrastructure.database.media_asset_model import MediaAssetModel
from modules.media.infrastructure.mappers.media_asset_mapper import MediaAssetMapper
from shared.domain.enums.publication_status import PublicationStatus


def test_media_asset_mapper_to_domain_maps_all_fields() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    media_asset = MediaAssetFactory.create(
        storage_path="media/mapped.png",
        filename="mapped.png",
        mime_type="image/jpeg",
        size=2048,
        width=640,
        height=480,
        checksum="mapped-checksum",
        metadata={"variant": "original"},
        alt_text="Mapped image",
        created_at=created_at,
    )
    model = MediaAssetMapper.to_model(media_asset)

    domain = MediaAssetMapper.to_domain(model)

    assert domain.id == media_asset.id
    assert domain.storage_path == "media/mapped.png"
    assert domain.filename == "mapped.png"
    assert domain.mime_type == "image/jpeg"
    assert domain.size == 2048
    assert domain.width == 640
    assert domain.height == 480
    assert domain.checksum == "mapped-checksum"
    assert domain.metadata == {"variant": "original"}
    assert domain.alt_text == "Mapped image"
    assert domain.publication_status == PublicationStatus.DRAFT
    assert domain.created_at == created_at
    assert domain.updated_at == created_at
    assert domain.deleted_at is None


def test_media_asset_mapper_update_model_applies_entity_state() -> None:
    media_asset = MediaAssetFactory.create(filename="old.png")
    model = MediaAssetModel(
        id=media_asset.id,
        storage_path="media/old.png",
        filename="old.png",
        mime_type="image/png",
        size=100,
        width=None,
        height=None,
        checksum=media_asset.checksum,
        metadata_={"source": "old"},
        alt_text="Old alt",
        publication_status=PublicationStatus.DRAFT,
        created_at=media_asset.created_at,
        updated_at=media_asset.created_at,
        deleted_at=None,
    )
    updated_at = datetime(2026, 2, 1, tzinfo=UTC)
    media_asset.soft_delete(at=updated_at)

    MediaAssetMapper.update_model(model, media_asset)

    assert model.filename == "old.png"
    assert model.updated_at == updated_at
    assert model.deleted_at == updated_at
