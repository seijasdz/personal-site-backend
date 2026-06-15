from uuid import UUID

from modules.technologies.application.commands.technology_commands import (
    CreateTechnologyCommand,
    DeleteTechnologyCommand,
    UpdateTechnologyCommand,
)
from modules.technologies.application.dto.technology_results import (
    TechnologyListResult,
    TechnologyResult,
)
from modules.technologies.presentation.requests.technology_requests import (
    CreateTechnologyRequest,
    UpdateTechnologyRequest,
)
from modules.technologies.presentation.responses.technology_responses import (
    TechnologyListItemResponse,
    TechnologyListResponse,
    TechnologyResponse,
)


class TechnologyPresentationMapper:
    @staticmethod
    def to_create_command(
        request: CreateTechnologyRequest,
        *,
        actor_id: UUID,
    ) -> CreateTechnologyCommand:
        return CreateTechnologyCommand(
            name=request.name,
            category=request.category,
            actor_id=actor_id,
            slug=request.slug,
            description=request.description,
            website=request.website,
            icon_media_id=_parse_optional_uuid(request.icon_media_id),
        )

    @staticmethod
    def to_update_command(
        technology_id: UUID,
        request: UpdateTechnologyRequest,
        *,
        actor_id: UUID,
    ) -> UpdateTechnologyCommand:
        return UpdateTechnologyCommand(
            technology_id=technology_id,
            name=request.name,
            category=request.category,
            actor_id=actor_id,
            slug=request.slug,
            description=request.description,
            website=request.website,
            icon_media_id=_parse_optional_uuid(request.icon_media_id),
        )

    @staticmethod
    def to_delete_command(
        technology_id: UUID,
        *,
        actor_id: UUID,
    ) -> DeleteTechnologyCommand:
        return DeleteTechnologyCommand(
            technology_id=technology_id,
            actor_id=actor_id,
        )

    @staticmethod
    def to_technology_response(result: TechnologyResult) -> TechnologyResponse:
        return TechnologyResponse(
            technology_id=result.technology_id,
            name=result.name,
            slug=result.slug,
            description=result.description,
            website=result.website,
            category=result.category,
            icon_media_id=result.icon_media_id,
            created_by=result.created_by,
            updated_by=result.updated_by,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_list_response(result: TechnologyListResult) -> TechnologyListResponse:
        return TechnologyListResponse(
            items=[
                TechnologyListItemResponse(
                    technology_id=item.technology_id,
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


def _parse_optional_uuid(value: str | None) -> UUID | None:
    if value is None or not value.strip():
        return None
    return UUID(value)
