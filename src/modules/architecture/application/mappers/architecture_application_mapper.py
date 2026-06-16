from modules.architecture.application.commands.architecture_entry_commands import (
    ArchitectureRelatedEntryCommand,
    ArchitectureTechnologyCommand,
)
from modules.architecture.application.dto.architecture_entry_results import (
    ArchitectureEntryListItemResult,
    ArchitectureEntryListResult,
    ArchitectureEntryResult,
    ArchitectureRelatedEntryResult,
    ArchitectureTechnologyResult,
)
from modules.architecture.domain.entities.architecture_entry import ArchitectureEntry
from modules.architecture.domain.value_objects.architecture_related_entry_link import (
    ArchitectureRelatedEntryLink,
)
from modules.architecture.domain.value_objects.architecture_technology_link import (
    ArchitectureTechnologyLink,
)
from shared.value_objects.seo_meta import SeoMeta


class ArchitectureApplicationMapper:
    @staticmethod
    def to_architecture_entry_result(
        architecture_entry: ArchitectureEntry,
    ) -> ArchitectureEntryResult:
        return ArchitectureEntryResult(
            architecture_entry_id=architecture_entry.id,
            title=architecture_entry.title,
            slug=architecture_entry.slug,
            summary=architecture_entry.summary,
            content=architecture_entry.content,
            publication_status=architecture_entry.publication_status,
            is_featured=architecture_entry.is_featured,
            publish_at=architecture_entry.publish_at,
            seo_meta=architecture_entry.seo_meta,
            cover_media_id=architecture_entry.cover_media_id,
            technologies=[
                ArchitectureTechnologyResult(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in architecture_entry.technologies
            ],
            related_entries=[
                ArchitectureRelatedEntryResult(
                    related_entry_id=link.related_entry_id,
                    display_order=link.display_order,
                )
                for link in architecture_entry.related_entries
            ],
            created_by=architecture_entry.created_by,
            updated_by=architecture_entry.updated_by,
            created_at=architecture_entry.created_at,
            updated_at=architecture_entry.updated_at,
        )

    @staticmethod
    def to_entry_list_item_result(
        architecture_entry: ArchitectureEntry,
    ) -> ArchitectureEntryListItemResult:
        return ArchitectureEntryListItemResult(
            architecture_entry_id=architecture_entry.id,
            title=architecture_entry.title,
            slug=architecture_entry.slug,
            summary=architecture_entry.summary,
            publication_status=architecture_entry.publication_status,
            is_featured=architecture_entry.is_featured,
            created_at=architecture_entry.created_at,
            updated_at=architecture_entry.updated_at,
        )

    @staticmethod
    def to_entry_list_result(
        *,
        items: list[ArchitectureEntry],
        page: int,
        page_size: int,
        total: int,
    ) -> ArchitectureEntryListResult:
        pages = (total + page_size - 1) // page_size if total else 0
        return ArchitectureEntryListResult(
            items=[
                ArchitectureApplicationMapper.to_entry_list_item_result(item)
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
        commands: list[ArchitectureTechnologyCommand] | None,
    ) -> list[ArchitectureTechnologyLink]:
        return [
            ArchitectureTechnologyLink(
                technology_id=command.technology_id,
                display_order=command.display_order,
            )
            for command in commands or []
        ]

    @staticmethod
    def to_related_entry_links(
        commands: list[ArchitectureRelatedEntryCommand] | None,
    ) -> list[ArchitectureRelatedEntryLink]:
        return [
            ArchitectureRelatedEntryLink(
                related_entry_id=command.related_entry_id,
                display_order=command.display_order,
            )
            for command in commands or []
        ]
