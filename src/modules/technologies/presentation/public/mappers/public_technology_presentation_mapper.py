from modules.technologies.application.dto.public_technology_results import (
    PublicTechnologyListResult,
    PublicTechnologyResult,
)
from modules.technologies.presentation.public.responses.public_technology_responses import (  # noqa: E501
    PublicTechnologyListItemResponse,
    PublicTechnologyListResponse,
    PublicTechnologyResponse,
)


class PublicTechnologyPresentationMapper:
    @staticmethod
    def to_technology_response(
        result: PublicTechnologyResult,
    ) -> PublicTechnologyResponse:
        return PublicTechnologyResponse(
            id=result.id,
            name=result.name,
            slug=result.slug,
            description=result.description,
            website=result.website,
            category=result.category,
            icon_media_id=result.icon_media_id,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_list_response(
        result: PublicTechnologyListResult,
    ) -> PublicTechnologyListResponse:
        return PublicTechnologyListResponse(
            items=[
                PublicTechnologyListItemResponse(
                    id=item.id,
                    name=item.name,
                    slug=item.slug,
                    category=item.category,
                    icon_media_id=item.icon_media_id,
                    created_at=item.created_at,
                    updated_at=item.updated_at,
                )
                for item in result.items
            ],
            page=result.page,
            page_size=result.page_size,
            total=result.total,
            pages=result.pages,
        )
