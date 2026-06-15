from modules.experience.domain.entities.experience_entry import ExperienceEntry
from modules.experience.domain.value_objects.experience_technology_link import (
    ExperienceTechnologyLink,
)
from modules.experience.infrastructure.database.experience_entry_model import (
    ExperienceEntryModel,
)
from modules.experience.infrastructure.database.experience_entry_technology_model import (  # noqa: E501
    ExperienceEntryTechnologyModel,
)


class ExperienceEntryMapper:
    @staticmethod
    def to_domain(
        model: ExperienceEntryModel,
        *,
        technology_models: list[ExperienceEntryTechnologyModel],
    ) -> ExperienceEntry:
        technologies = sorted(technology_models, key=lambda item: item.display_order)
        return ExperienceEntry(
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
                ExperienceTechnologyLink(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in technologies
            ],
            created_by=model.created_by,
            updated_by=model.updated_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: ExperienceEntry) -> ExperienceEntryModel:
        return ExperienceEntryModel(
            id=entity.id,
            company=entity.company,
            company_url=entity.company_url,
            position=entity.position,
            description=entity.description,
            start_date=entity.start_date,
            end_date=entity.end_date,
            is_current=entity.is_current,
            display_order=entity.display_order,
            logo_media_id=entity.logo_media_id,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    @staticmethod
    def update_model(model: ExperienceEntryModel, entity: ExperienceEntry) -> None:
        model.company = entity.company
        model.company_url = entity.company_url
        model.position = entity.position
        model.description = entity.description
        model.start_date = entity.start_date
        model.end_date = entity.end_date
        model.is_current = entity.is_current
        model.display_order = entity.display_order
        model.logo_media_id = entity.logo_media_id
        model.updated_by = entity.updated_by
        model.updated_at = entity.updated_at

    @staticmethod
    def to_technology_models(
        entity: ExperienceEntry,
    ) -> list[ExperienceEntryTechnologyModel]:
        return [
            ExperienceEntryTechnologyModel(
                experience_entry_id=entity.id,
                technology_id=link.technology_id,
                display_order=link.display_order,
            )
            for link in entity.technologies
        ]
