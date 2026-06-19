from modules.experience.domain.read_models.public_experience_read_models import (
    PublicExperienceListItemReadModel,
    PublicExperienceTechnologyReadModel,
)
from modules.experience.infrastructure.database.experience_entry_model import (
    ExperienceEntryModel,
)
from modules.experience.infrastructure.database.experience_entry_technology_model import (  # noqa: E501
    ExperienceEntryTechnologyModel,
)


def map_list_item_model(
    model: ExperienceEntryModel,
    *,
    technology_models: list[ExperienceEntryTechnologyModel],
) -> PublicExperienceListItemReadModel:
    technologies = sorted(technology_models, key=lambda item: item.display_order)
    return PublicExperienceListItemReadModel(
        id=model.id,
        company=model.company,
        company_url=model.company_url,
        position=model.position,
        description=model.description,
        start_date=model.start_date,
        end_date=model.end_date,
        is_current=model.is_current,
        display_order=model.display_order,
        logo_media_id=model.logo_media_id,
        technologies=[
            PublicExperienceTechnologyReadModel(
                technology_id=link.technology_id,
                display_order=link.display_order,
            )
            for link in technologies
        ],
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
