from uuid import UUID

from modules.experience.application.commands.experience_commands import (
    CreateExperienceEntryCommand,
    DeleteExperienceEntryCommand,
    ExperienceTechnologyCommand,
    UpdateExperienceEntryCommand,
)
from modules.experience.application.dto.experience_results import (
    ExperienceEntryListResult,
    ExperienceEntryResult,
)
from modules.experience.presentation.requests.experience_requests import (
    CreateExperienceRequest,
    UpdateExperienceRequest,
)
from modules.experience.presentation.responses.experience_responses import (
    ExperienceListItemResponse,
    ExperienceListResponse,
    ExperienceResponse,
    ExperienceTechnologyResponse,
)


class ExperiencePresentationMapper:
    @staticmethod
    def to_create_command(
        request: CreateExperienceRequest,
        *,
        actor_id: UUID,
    ) -> CreateExperienceEntryCommand:
        return CreateExperienceEntryCommand(
            company=request.company,
            company_url=request.company_url,
            position=request.position,
            description=request.description,
            start_date=request.start_date,
            end_date=request.end_date,
            is_current=request.is_current,
            display_order=request.display_order,
            logo_media_id=request.logo_media_id,
            technologies=_to_technology_commands(request.technologies),
            actor_id=actor_id,
        )

    @staticmethod
    def to_update_command(
        experience_id: UUID,
        request: UpdateExperienceRequest,
        *,
        actor_id: UUID,
    ) -> UpdateExperienceEntryCommand:
        return UpdateExperienceEntryCommand(
            experience_id=experience_id,
            company=request.company,
            company_url=request.company_url,
            position=request.position,
            description=request.description,
            start_date=request.start_date,
            end_date=request.end_date,
            is_current=request.is_current,
            display_order=request.display_order,
            logo_media_id=request.logo_media_id,
            technologies=_to_technology_commands(request.technologies),
            actor_id=actor_id,
        )

    @staticmethod
    def to_delete_command(
        experience_id: UUID,
        *,
        actor_id: UUID,
    ) -> DeleteExperienceEntryCommand:
        return DeleteExperienceEntryCommand(
            experience_id=experience_id,
            actor_id=actor_id,
        )

    @staticmethod
    def to_experience_response(result: ExperienceEntryResult) -> ExperienceResponse:
        return ExperienceResponse(
            experience_id=result.experience_id,
            company=result.company,
            company_url=result.company_url,
            position=result.position,
            description=result.description,
            start_date=result.start_date,
            end_date=result.end_date,
            is_current=result.is_current,
            display_order=result.display_order,
            logo_media_id=result.logo_media_id,
            technologies=[
                ExperienceTechnologyResponse(
                    technology_id=item.technology_id,
                    display_order=item.display_order,
                )
                for item in result.technologies
            ],
            created_by=result.created_by,
            updated_by=result.updated_by,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_list_response(result: ExperienceEntryListResult) -> ExperienceListResponse:
        return ExperienceListResponse(
            items=[
                ExperienceListItemResponse(
                    experience_id=item.experience_id,
                    company=item.company,
                    position=item.position,
                    start_date=item.start_date,
                    end_date=item.end_date,
                    is_current=item.is_current,
                    display_order=item.display_order,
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


def _to_technology_commands(
    technologies,
) -> list[ExperienceTechnologyCommand]:
    return [
        ExperienceTechnologyCommand(
            technology_id=item.technology_id,
            display_order=item.display_order,
        )
        for item in technologies
    ]
