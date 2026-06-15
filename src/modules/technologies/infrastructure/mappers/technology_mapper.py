from modules.technologies.domain.entities.technology import Technology
from modules.technologies.infrastructure.database.technology_model import (
    TechnologyModel,
)


class TechnologyMapper:
    @staticmethod
    def to_domain(model: TechnologyModel) -> Technology:
        return Technology(
            id=model.id,
            name=model.name,
            slug=model.slug,
            description=model.description,
            website=model.website,
            category=model.category,
            icon_media_id=model.icon_media_id,
            created_by=model.created_by,
            updated_by=model.updated_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
            deleted_at=model.deleted_at,
        )

    @staticmethod
    def to_model(entity: Technology) -> TechnologyModel:
        return TechnologyModel(
            id=entity.id,
            name=entity.name,
            slug=entity.slug,
            description=entity.description,
            website=entity.website,
            category=entity.category,
            icon_media_id=entity.icon_media_id,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            deleted_at=entity.deleted_at,
        )

    @staticmethod
    def update_model(model: TechnologyModel, entity: Technology) -> None:
        model.name = entity.name
        model.slug = entity.slug
        model.description = entity.description
        model.website = entity.website
        model.category = entity.category
        model.icon_media_id = entity.icon_media_id
        model.updated_by = entity.updated_by
        model.updated_at = entity.updated_at
        model.deleted_at = entity.deleted_at
