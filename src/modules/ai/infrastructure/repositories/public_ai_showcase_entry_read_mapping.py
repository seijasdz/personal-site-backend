from modules.ai.domain.read_models.public_ai_showcase_entry_read_models import (
    PublicAiShowcaseEntryDetailReadModel,
    PublicAiShowcaseEntryListItemReadModel,
    PublicAiShowcaseTechnologyReadModel,
)
from modules.ai.infrastructure.database.ai_showcase_models import (
    AiShowcaseEntryModel,
    AiShowcaseEntryTechnologyModel,
)
from shared.value_objects.seo_meta import SeoMeta


def map_list_item_model(
    model: AiShowcaseEntryModel,
) -> PublicAiShowcaseEntryListItemReadModel:
    return PublicAiShowcaseEntryListItemReadModel(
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
    model: AiShowcaseEntryModel,
    *,
    technology_models: list[AiShowcaseEntryTechnologyModel],
) -> PublicAiShowcaseEntryDetailReadModel:
    seo_meta_data = model.seo_meta or {}
    return PublicAiShowcaseEntryDetailReadModel(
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
            PublicAiShowcaseTechnologyReadModel(
                technology_id=technology.technology_id,
                display_order=technology.display_order,
            )
            for technology in technology_models
        ],
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
