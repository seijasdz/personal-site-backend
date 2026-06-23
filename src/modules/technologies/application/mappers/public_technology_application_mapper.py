from modules.technologies.application.dto.public_technology_results import (
    PublicTechnologyListItemResult,
    PublicTechnologyListResult,
    PublicTechnologyResult,
)
from modules.technologies.domain.read_models.public_technology_read_models import (
    PublicTechnologyDetailReadModel,
    PublicTechnologyListItemReadModel,
)


class PublicTechnologyApplicationMapper:
    @staticmethod
    def to_detail_result(
        read_model: PublicTechnologyDetailReadModel,
    ) -> PublicTechnologyResult:
        return PublicTechnologyResult(
            id=read_model.id,
            name=read_model.name,
            slug=read_model.slug,
            description=read_model.description,
            website=read_model.website,
            category=read_model.category,
            icon_media_id=read_model.icon_media_id,
            created_at=read_model.created_at,
            updated_at=read_model.updated_at,
        )

    @staticmethod
    def to_list_item_result(
        read_model: PublicTechnologyListItemReadModel,
    ) -> PublicTechnologyListItemResult:
        return PublicTechnologyListItemResult(
            id=read_model.id,
            name=read_model.name,
            slug=read_model.slug,
            category=read_model.category,
            icon_media_id=read_model.icon_media_id,
            created_at=read_model.created_at,
            updated_at=read_model.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[PublicTechnologyListItemReadModel],
        page: int,
        page_size: int,
        total: int,
    ) -> PublicTechnologyListResult:
        list_items = [
            PublicTechnologyApplicationMapper.to_list_item_result(item)
            for item in items
        ]
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return PublicTechnologyListResult(
            items=list_items,
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )
