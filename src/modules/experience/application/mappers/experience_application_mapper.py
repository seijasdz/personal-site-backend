from modules.experience.application.commands.experience_commands import (
    ExperienceTechnologyCommand,
)
from modules.experience.application.dto.experience_results import (
    ExperienceEntryListItemResult,
    ExperienceEntryListResult,
    ExperienceEntryResult,
    ExperienceTechnologyResult,
)
from modules.experience.domain.entities.experience_entry import ExperienceEntry
from modules.experience.domain.value_objects.experience_technology_link import (
    ExperienceTechnologyLink,
)


class ExperienceApplicationMapper:
    @staticmethod
    def to_technology_links(
        commands: list[ExperienceTechnologyCommand] | None,
    ) -> list[ExperienceTechnologyLink]:
        return [
            ExperienceTechnologyLink(
                technology_id=command.technology_id,
                display_order=command.display_order,
            )
            for command in commands or []
        ]

    @staticmethod
    def to_experience_result(entry: ExperienceEntry) -> ExperienceEntryResult:
        return ExperienceEntryResult(
            experience_id=entry.id,
            company=entry.company,
            company_url=entry.company_url,
            position=entry.position,
            description=entry.description,
            start_date=entry.start_date,
            end_date=entry.end_date,
            is_current=entry.is_current,
            display_order=entry.display_order,
            logo_media_id=entry.logo_media_id,
            technologies=[
                ExperienceTechnologyResult(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in entry.technologies
            ],
            created_by=entry.created_by,
            updated_by=entry.updated_by,
            created_at=entry.created_at,
            updated_at=entry.updated_at,
        )

    @staticmethod
    def to_list_item_result(entry: ExperienceEntry) -> ExperienceEntryListItemResult:
        return ExperienceEntryListItemResult(
            experience_id=entry.id,
            company=entry.company,
            position=entry.position,
            start_date=entry.start_date,
            end_date=entry.end_date,
            is_current=entry.is_current,
            display_order=entry.display_order,
            created_at=entry.created_at,
            updated_at=entry.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[ExperienceEntry],
        page: int,
        page_size: int,
        total: int,
        pages: int,
    ) -> ExperienceEntryListResult:
        return ExperienceEntryListResult(
            items=[
                ExperienceApplicationMapper.to_list_item_result(item) for item in items
            ],
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )
