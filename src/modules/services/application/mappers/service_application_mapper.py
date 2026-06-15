from modules.services.application.dto.service_results import (
    ServiceListItemResult,
    ServiceListResult,
    ServiceResult,
)
from modules.services.domain.entities.service import Service


class ServiceApplicationMapper:
    @staticmethod
    def to_service_result(service: Service) -> ServiceResult:
        return ServiceResult(
            service_id=service.id,
            title=service.title,
            slug=service.slug,
            summary=service.summary,
            description=service.description,
            icon_key=service.icon_key,
            display_order=service.display_order,
            is_active=service.is_active,
            created_by=service.created_by,
            updated_by=service.updated_by,
            created_at=service.created_at,
            updated_at=service.updated_at,
        )

    @staticmethod
    def to_list_item_result(service: Service) -> ServiceListItemResult:
        return ServiceListItemResult(
            service_id=service.id,
            title=service.title,
            slug=service.slug,
            icon_key=service.icon_key,
            display_order=service.display_order,
            is_active=service.is_active,
            created_at=service.created_at,
            updated_at=service.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[Service],
        page: int,
        page_size: int,
        total: int,
        pages: int,
    ) -> ServiceListResult:
        return ServiceListResult(
            items=[
                ServiceApplicationMapper.to_list_item_result(item) for item in items
            ],
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )
