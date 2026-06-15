from modules.technologies.application.dto.technology_results import (
    TechnologyListItemResult,
    TechnologyListResult,
    TechnologyResult,
)
from modules.technologies.domain.entities.technology import Technology


class TechnologyApplicationMapper:
    @staticmethod
    def to_technology_result(technology: Technology) -> TechnologyResult:
        return TechnologyResult(
            technology_id=technology.id,
            name=technology.name,
            slug=technology.slug,
            description=technology.description,
            website=technology.website,
            category=technology.category,
            icon_media_id=technology.icon_media_id,
            created_by=technology.created_by,
            updated_by=technology.updated_by,
            created_at=technology.created_at,
            updated_at=technology.updated_at,
        )

    @staticmethod
    def to_list_item_result(technology: Technology) -> TechnologyListItemResult:
        return TechnologyListItemResult(
            technology_id=technology.id,
            name=technology.name,
            slug=technology.slug,
            category=technology.category,
            icon_media_id=technology.icon_media_id,
            created_at=technology.created_at,
            updated_at=technology.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[Technology],
        page: int,
        page_size: int,
        total: int,
        pages: int,
    ) -> TechnologyListResult:
        return TechnologyListResult(
            items=[
                TechnologyApplicationMapper.to_list_item_result(item) for item in items
            ],
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )
