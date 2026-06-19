from modules.experience.application.dto.public_experience_results import (
    PublicExperienceListResult,
)
from modules.experience.presentation.public.responses.public_experience_responses import (
    PublicExperienceListItemResponse,
    PublicExperienceListResponse,
    PublicExperienceTechnologyResponse,
)


class PublicExperiencePresentationMapper:
    @staticmethod
    def to_list_response(
        result: PublicExperienceListResult,
    ) -> PublicExperienceListResponse:
        return PublicExperienceListResponse(
            items=[
                PublicExperienceListItemResponse(
                    id=item.id,
                    company=item.company,
                    company_url=item.company_url,
                    position=item.position,
                    description=item.description,
                    start_date=item.start_date,
                    end_date=item.end_date,
                    is_current=item.is_current,
                    display_order=item.display_order,
                    logo_media_id=item.logo_media_id,
                    technologies=[
                        PublicExperienceTechnologyResponse(
                            technology_id=technology.technology_id,
                            display_order=technology.display_order,
                        )
                        for technology in item.technologies
                    ],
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
