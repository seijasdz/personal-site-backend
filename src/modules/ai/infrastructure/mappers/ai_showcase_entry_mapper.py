from modules.ai.domain.entities.ai_showcase_entry import AiShowcaseEntry
from modules.ai.domain.value_objects.ai_showcase_related_entry_link import (
    AiShowcaseRelatedEntryLink,
)
from modules.ai.domain.value_objects.ai_showcase_technology_link import (
    AiShowcaseTechnologyLink,
)
from modules.ai.infrastructure.database.ai_showcase_models import (
    AiShowcaseEntryModel,
    AiShowcaseEntryTechnologyModel,
    AiShowcaseRelatedEntryModel,
)
from shared.value_objects.seo_meta import SeoMeta


class AiShowcaseEntryMapper:
    @staticmethod
    def to_domain(
        model: AiShowcaseEntryModel,
        *,
        technology_models: list[AiShowcaseEntryTechnologyModel],
        related_entry_models: list[AiShowcaseRelatedEntryModel],
    ) -> AiShowcaseEntry:
        technologies = sorted(technology_models, key=lambda item: item.display_order)
        related_entries = sorted(
            related_entry_models,
            key=lambda item: item.display_order,
        )
        seo_meta_data = model.seo_meta or {}
        return AiShowcaseEntry(
            id=model.id,
            title=model.title,
            slug=model.slug,
            summary=model.summary,
            content=model.content,
            publication_status=model.publication_status,
            is_featured=model.is_featured,
            publish_at=model.publish_at,
            seo_meta=SeoMeta(
                title=seo_meta_data.get("title", ""),
                description=seo_meta_data.get("description", ""),
                keywords=seo_meta_data.get("keywords", ""),
                og_image=seo_meta_data.get("og_image", ""),
            ),
            cover_media_id=model.cover_media_id,
            technologies=[
                AiShowcaseTechnologyLink(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in technologies
            ],
            related_entries=[
                AiShowcaseRelatedEntryLink(
                    related_entry_id=link.related_entry_id,
                    display_order=link.display_order,
                )
                for link in related_entries
            ],
            created_by=model.created_by,
            updated_by=model.updated_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
            deleted_at=model.deleted_at,
        )

    @staticmethod
    def to_model(entity: AiShowcaseEntry) -> AiShowcaseEntryModel:
        model = AiShowcaseEntryModel(
            id=entity.id,
            title=entity.title,
            slug=entity.slug,
            summary=entity.summary,
            content=entity.content,
            publication_status=entity.publication_status,
            is_featured=entity.is_featured,
            publish_at=entity.publish_at,
            seo_meta=_seo_meta_to_dict(entity.seo_meta),
            cover_media_id=entity.cover_media_id,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            deleted_at=entity.deleted_at,
        )
        AiShowcaseEntryMapper.apply_search_vector(model)
        return model

    @staticmethod
    def update_model(model: AiShowcaseEntryModel, entity: AiShowcaseEntry) -> None:
        model.title = entity.title
        model.slug = entity.slug
        model.summary = entity.summary
        model.content = entity.content
        model.publication_status = entity.publication_status
        model.is_featured = entity.is_featured
        model.publish_at = entity.publish_at
        model.seo_meta = _seo_meta_to_dict(entity.seo_meta)
        model.cover_media_id = entity.cover_media_id
        model.updated_by = entity.updated_by
        model.updated_at = entity.updated_at
        model.deleted_at = entity.deleted_at
        AiShowcaseEntryMapper.apply_search_vector(model)

    @staticmethod
    def apply_search_vector(model: AiShowcaseEntryModel) -> None:
        from sqlalchemy import func

        search_text = " ".join(
            part for part in (model.title, model.summary, model.content) if part
        )
        model.search_vector = func.to_tsvector("english", search_text)

    @staticmethod
    def to_technology_models(
        entity: AiShowcaseEntry,
    ) -> list[AiShowcaseEntryTechnologyModel]:
        return [
            AiShowcaseEntryTechnologyModel(
                ai_showcase_entry_id=entity.id,
                technology_id=link.technology_id,
                display_order=link.display_order,
            )
            for link in entity.technologies
        ]

    @staticmethod
    def to_related_entry_models(
        entity: AiShowcaseEntry,
    ) -> list[AiShowcaseRelatedEntryModel]:
        return [
            AiShowcaseRelatedEntryModel(
                ai_showcase_entry_id=entity.id,
                related_entry_id=link.related_entry_id,
                display_order=link.display_order,
            )
            for link in entity.related_entries
        ]


def _seo_meta_to_dict(seo_meta: SeoMeta) -> dict[str, str]:
    return {
        "title": seo_meta.title,
        "description": seo_meta.description,
        "keywords": seo_meta.keywords,
        "og_image": seo_meta.og_image,
    }
