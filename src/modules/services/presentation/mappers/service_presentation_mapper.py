from uuid import UUID

from modules.services.application.commands.service_commands import (
    CreateServiceCommand,
    DeleteServiceCommand,
    UpdateServiceCommand,
)
from modules.services.application.dto.service_results import (
    ServiceListResult,
    ServiceResult,
)
from modules.services.presentation.requests.service_requests import (
    CreateServiceRequest,
    UpdateServiceRequest,
)
from modules.services.presentation.responses.service_responses import (
    ServiceListItemResponse,
    ServiceListResponse,
    ServiceResponse,
)


class ServicePresentationMapper:
    @staticmethod
    def to_create_command(
        request: CreateServiceRequest,
        *,
        actor_id: UUID,
    ) -> CreateServiceCommand:
        return CreateServiceCommand(
            title=request.title,
            summary=request.summary,
            description=request.description,
            icon_key=request.icon_key,
            display_order=request.display_order,
            is_active=request.is_active,
            actor_id=actor_id,
            slug=request.slug,
        )

    @staticmethod
    def to_update_command(
        service_id: UUID,
        request: UpdateServiceRequest,
        *,
        actor_id: UUID,
    ) -> UpdateServiceCommand:
        return UpdateServiceCommand(
            service_id=service_id,
            title=request.title,
            summary=request.summary,
            description=request.description,
            icon_key=request.icon_key,
            display_order=request.display_order,
            is_active=request.is_active,
            actor_id=actor_id,
            slug=request.slug,
        )

    @staticmethod
    def to_delete_command(
        service_id: UUID,
        *,
        actor_id: UUID,
    ) -> DeleteServiceCommand:
        return DeleteServiceCommand(
            service_id=service_id,
            actor_id=actor_id,
        )

    @staticmethod
    def to_service_response(result: ServiceResult) -> ServiceResponse:
        return ServiceResponse(
            service_id=result.service_id,
            title=result.title,
            slug=result.slug,
            summary=result.summary,
            description=result.description,
            icon_key=result.icon_key,
            display_order=result.display_order,
            is_active=result.is_active,
            created_by=result.created_by,
            updated_by=result.updated_by,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_list_response(result: ServiceListResult) -> ServiceListResponse:
        return ServiceListResponse(
            items=[
                ServiceListItemResponse(
                    service_id=item.service_id,
                    title=item.title,
                    slug=item.slug,
                    icon_key=item.icon_key,
                    display_order=item.display_order,
                    is_active=item.is_active,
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
