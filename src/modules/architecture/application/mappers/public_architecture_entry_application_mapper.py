from modules.architecture.application.dto.public_architecture_entry_results import (
    PublicArchitectureEntryListItemResult,
    PublicArchitectureEntryListResult,
    PublicArchitectureEntryResult,
    PublicArchitectureTechnologyResult,
)
from modules.architecture.domain.read_models.public_architecture_entry_read_models import (
    PublicArchitectureEntryDetailReadModel,
    PublicArchitectureEntryListFilters,
    PublicArchitectureEntryListItemReadModel,
)


class PublicArchitectureEntryApplicationMapper:
    @staticmethod
    def to_detail_result(
        read_model: PublicArchitectureEntryDetailReadModel,
    ) -> PublicArchitectureEntryResult:
        return PublicArchitectureEntryResult(
            id=read_model.id,
            title=read_model.title,
            slug=read_model.slug,
            summary=read_model.summary,
            content=read_model.content,
            is_featured=read_model.is_featured,
            seo_meta=read_model.seo_meta,
            cover_media_id=read_model.cover_media_id,
            technologies=[
                PublicArchitectureTechnologyResult(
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
        read_model: PublicArchitectureEntryListItemReadModel,
    ) -> PublicArchitectureEntryListItemResult:
        return PublicArchitectureEntryListItemResult(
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
        items: list[PublicArchitectureEntryListItemReadModel],
        page: int,
        page_size: int,
        total: int,
    ) -> PublicArchitectureEntryListResult:
        list_items = [
            PublicArchitectureEntryApplicationMapper.to_list_item_result(item)
            for item in items
        ]
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return PublicArchitectureEntryListResult(
            items=list_items,
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )

    @staticmethod
    def to_list_filters(*, featured: bool | None) -> PublicArchitectureEntryListFilters:
        return PublicArchitectureEntryListFilters(featured=featured)
