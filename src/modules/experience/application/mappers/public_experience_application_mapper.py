from modules.experience.application.dto.public_experience_results import (
    PublicExperienceListItemResult,
    PublicExperienceListResult,
    PublicExperienceTechnologyResult,
)
from modules.experience.domain.read_models.public_experience_read_models import (
    PublicExperienceListItemReadModel,
)


class PublicExperienceApplicationMapper:
    @staticmethod
    def to_list_item_result(
        read_model: PublicExperienceListItemReadModel,
    ) -> PublicExperienceListItemResult:
        return PublicExperienceListItemResult(
            id=read_model.id,
            company=read_model.company,
            company_url=read_model.company_url,
            position=read_model.position,
            description=read_model.description,
            start_date=read_model.start_date,
            end_date=read_model.end_date,
            is_current=read_model.is_current,
            display_order=read_model.display_order,
            logo_media_id=read_model.logo_media_id,
            technologies=[
                PublicExperienceTechnologyResult(
                    technology_id=technology.technology_id,
                    display_order=technology.display_order,
                )
                for technology in read_model.technologies
            ],
            created_at=read_model.created_at,
            updated_at=read_model.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[PublicExperienceListItemReadModel],
        page: int,
        page_size: int,
        total: int,
    ) -> PublicExperienceListResult:
        list_items = [
            PublicExperienceApplicationMapper.to_list_item_result(item)
            for item in items
        ]
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return PublicExperienceListResult(
            items=list_items,
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )
