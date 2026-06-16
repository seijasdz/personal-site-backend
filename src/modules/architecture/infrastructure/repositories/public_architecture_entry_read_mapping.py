from modules.architecture.domain.read_models.public_architecture_entry_read_models import (
    PublicArchitectureEntryDetailReadModel,
    PublicArchitectureEntryListItemReadModel,
    PublicArchitectureTechnologyReadModel,
)
from modules.architecture.infrastructure.database.architecture_models import (
    ArchitectureEntryModel,
    ArchitectureEntryTechnologyModel,
)
from shared.value_objects.seo_meta import SeoMeta


def map_list_item_model(
    model: ArchitectureEntryModel,
) -> PublicArchitectureEntryListItemReadModel:
    return PublicArchitectureEntryListItemReadModel(
        id=model.id,
        title=model.title,
        slug=model.slug,
        summary=model.summary,
        is_featured=model.is_featured,
        cover_media_id=model.cover_media_id,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def map_detail_model(
    model: ArchitectureEntryModel,
    *,
    technology_models: list[ArchitectureEntryTechnologyModel],
) -> PublicArchitectureEntryDetailReadModel:
    seo_meta_data = model.seo_meta or {}
    return PublicArchitectureEntryDetailReadModel(
        id=model.id,
        title=model.title,
        slug=model.slug,
        summary=model.summary,
        content=model.content,
        is_featured=model.is_featured,
        seo_meta=SeoMeta(
            title=seo_meta_data.get("title", ""),
            description=seo_meta_data.get("description", ""),
            keywords=seo_meta_data.get("keywords", ""),
            og_image=seo_meta_data.get("og_image", ""),
        ),
        cover_media_id=model.cover_media_id,
        technologies=[
            PublicArchitectureTechnologyReadModel(
                technology_id=technology.technology_id,
                display_order=technology.display_order,
            )
            for technology in technology_models
        ],
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
