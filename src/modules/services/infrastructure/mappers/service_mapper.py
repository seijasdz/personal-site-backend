from modules.services.domain.entities.service import Service
from modules.services.infrastructure.database.service_model import ServiceModel


class ServiceMapper:
    @staticmethod
    def to_domain(model: ServiceModel) -> Service:
        return Service(
            id=model.id,
            title=model.title,
            slug=model.slug,
            summary=model.summary,
            description=model.description,
            icon_key=model.icon_key,
            display_order=model.display_order,
            is_active=model.is_active,
            created_by=model.created_by,
            updated_by=model.updated_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: Service) -> ServiceModel:
        return ServiceModel(
            id=entity.id,
            title=entity.title,
            slug=entity.slug,
            summary=entity.summary,
            description=entity.description,
            icon_key=entity.icon_key,
            display_order=entity.display_order,
            is_active=entity.is_active,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    @staticmethod
    def update_model(model: ServiceModel, entity: Service) -> None:
        model.title = entity.title
        model.slug = entity.slug
        model.summary = entity.summary
        model.description = entity.description
        model.icon_key = entity.icon_key
        model.display_order = entity.display_order
        model.is_active = entity.is_active
        model.updated_by = entity.updated_by
        model.updated_at = entity.updated_at
