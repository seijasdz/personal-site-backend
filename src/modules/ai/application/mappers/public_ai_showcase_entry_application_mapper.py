from modules.ai.application.dto.public_ai_showcase_entry_results import (
    PublicAiShowcaseEntryListItemResult,
    PublicAiShowcaseEntryListResult,
    PublicAiShowcaseEntryResult,
    PublicAiShowcaseTechnologyResult,
)
from modules.ai.domain.read_models.public_ai_showcase_entry_read_models import (
    PublicAiShowcaseEntryDetailReadModel,
    PublicAiShowcaseEntryListFilters,
    PublicAiShowcaseEntryListItemReadModel,
)


class PublicAiShowcaseEntryApplicationMapper:
    @staticmethod
    def to_detail_result(
        read_model: PublicAiShowcaseEntryDetailReadModel,
    ) -> PublicAiShowcaseEntryResult:
        return PublicAiShowcaseEntryResult(
            id=read_model.id,
            title=read_model.title,
            slug=read_model.slug,
            summary=read_model.summary,
            content=read_model.content,
            is_featured=read_model.is_featured,
            seo_meta=read_model.seo_meta,
            cover_media_id=read_model.cover_media_id,
            technologies=[
                PublicAiShowcaseTechnologyResult(
                    technology_id=technology.technology_id,
                    display_order=technology.display_order,
                )
                for technology in read_model.technologies
            ],
            created_at=read_model.created_at,
            updated_at=read_model.updated_at,
        )

    @staticmethod
    def to_list_item_result(
        read_model: PublicAiShowcaseEntryListItemReadModel,
    ) -> PublicAiShowcaseEntryListItemResult:
        return PublicAiShowcaseEntryListItemResult(
            id=read_model.id,
            title=read_model.title,
            slug=read_model.slug,
            summary=read_model.summary,
            is_featured=read_model.is_featured,
            cover_media_id=read_model.cover_media_id,
            created_at=read_model.created_at,
            updated_at=read_model.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[PublicAiShowcaseEntryListItemReadModel],
        page: int,
        page_size: int,
        total: int,
    ) -> PublicAiShowcaseEntryListResult:
        list_items = [
            PublicAiShowcaseEntryApplicationMapper.to_list_item_result(item)
            for item in items
        ]
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return PublicAiShowcaseEntryListResult(
            items=list_items,
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )

    @staticmethod
    def to_list_filters(*, featured: bool | None) -> PublicAiShowcaseEntryListFilters:
        return PublicAiShowcaseEntryListFilters(featured=featured)
