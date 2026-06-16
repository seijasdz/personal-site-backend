from modules.ai.application.commands.ai_showcase_entry_commands import (
    AiShowcaseRelatedEntryCommand,
    AiShowcaseTechnologyCommand,
)
from modules.ai.application.dto.ai_showcase_entry_results import (
    AiShowcaseEntryListItemResult,
    AiShowcaseEntryListResult,
    AiShowcaseEntryResult,
    AiShowcaseRelatedEntryResult,
    AiShowcaseTechnologyResult,
)
from modules.ai.domain.entities.ai_showcase_entry import AiShowcaseEntry
from modules.ai.domain.value_objects.ai_showcase_related_entry_link import (
    AiShowcaseRelatedEntryLink,
)
from modules.ai.domain.value_objects.ai_showcase_technology_link import (
    AiShowcaseTechnologyLink,
)
from shared.value_objects.seo_meta import SeoMeta


class AiShowcaseApplicationMapper:
    @staticmethod
    def to_ai_showcase_entry_result(
        ai_showcase_entry: AiShowcaseEntry,
    ) -> AiShowcaseEntryResult:
        return AiShowcaseEntryResult(
            ai_showcase_entry_id=ai_showcase_entry.id,
            title=ai_showcase_entry.title,
            slug=ai_showcase_entry.slug,
            summary=ai_showcase_entry.summary,
            content=ai_showcase_entry.content,
            publication_status=ai_showcase_entry.publication_status,
            is_featured=ai_showcase_entry.is_featured,
            publish_at=ai_showcase_entry.publish_at,
            seo_meta=ai_showcase_entry.seo_meta,
            cover_media_id=ai_showcase_entry.cover_media_id,
            technologies=[
                AiShowcaseTechnologyResult(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in ai_showcase_entry.technologies
            ],
            related_entries=[
                AiShowcaseRelatedEntryResult(
                    related_entry_id=link.related_entry_id,
                    display_order=link.display_order,
                )
                for link in ai_showcase_entry.related_entries
            ],
            created_by=ai_showcase_entry.created_by,
            updated_by=ai_showcase_entry.updated_by,
            created_at=ai_showcase_entry.created_at,
            updated_at=ai_showcase_entry.updated_at,
        )

    @staticmethod
    def to_entry_list_item_result(
        ai_showcase_entry: AiShowcaseEntry,
    ) -> AiShowcaseEntryListItemResult:
        return AiShowcaseEntryListItemResult(
            ai_showcase_entry_id=ai_showcase_entry.id,
            title=ai_showcase_entry.title,
            slug=ai_showcase_entry.slug,
            summary=ai_showcase_entry.summary,
            publication_status=ai_showcase_entry.publication_status,
            is_featured=ai_showcase_entry.is_featured,
            created_at=ai_showcase_entry.created_at,
            updated_at=ai_showcase_entry.updated_at,
        )

    @staticmethod
    def to_entry_list_result(
        *,
        items: list[AiShowcaseEntry],
        page: int,
        page_size: int,
        total: int,
    ) -> AiShowcaseEntryListResult:
        pages = (total + page_size - 1) // page_size if total else 0
        return AiShowcaseEntryListResult(
            items=[
                AiShowcaseApplicationMapper.to_entry_list_item_result(item)
                for item in items
            ],
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )

    @staticmethod
    def resolve_seo_meta(seo_meta: SeoMeta | None) -> SeoMeta:
        return seo_meta or SeoMeta()

    @staticmethod
    def to_technology_links(
        commands: list[AiShowcaseTechnologyCommand] | None,
    ) -> list[AiShowcaseTechnologyLink]:
        return [
            AiShowcaseTechnologyLink(
                technology_id=command.technology_id,
                display_order=command.display_order,
            )
            for command in commands or []
        ]

    @staticmethod
    def to_related_entry_links(
        commands: list[AiShowcaseRelatedEntryCommand] | None,
    ) -> list[AiShowcaseRelatedEntryLink]:
        return [
            AiShowcaseRelatedEntryLink(
                related_entry_id=command.related_entry_id,
                display_order=command.display_order,
            )
            for command in commands or []
        ]
