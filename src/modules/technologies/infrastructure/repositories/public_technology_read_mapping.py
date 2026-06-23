from modules.technologies.domain.read_models.public_technology_read_models import (
    PublicTechnologyDetailReadModel,
    PublicTechnologyListItemReadModel,
)
from modules.technologies.infrastructure.database.technology_model import (
    TechnologyModel,
)


def map_detail_model(model: TechnologyModel) -> PublicTechnologyDetailReadModel:
    return PublicTechnologyDetailReadModel(
        id=model.id,
        name=model.name,
        slug=model.slug,
        description=model.description,
        website=model.website,
        category=model.category,
        icon_media_id=model.icon_media_id,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def map_list_item_model(model: TechnologyModel) -> PublicTechnologyListItemReadModel:
    return PublicTechnologyListItemReadModel(
        id=model.id,
        name=model.name,
        slug=model.slug,
        category=model.category,
        icon_media_id=model.icon_media_id,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
