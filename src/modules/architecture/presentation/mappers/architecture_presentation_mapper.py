from uuid import UUID

from modules.architecture.application.commands.architecture_entry_commands import (
    ArchitectureRelatedEntryCommand,
    ArchitectureTechnologyCommand,
    ArchiveArchitectureEntryCommand,
    CreateArchitectureEntryCommand,
    DeleteArchitectureEntryCommand,
    PublishArchitectureEntryCommand,
    UpdateArchitectureEntryCommand,
)
from modules.architecture.application.dto.architecture_entry_results import (
    ArchitectureEntryListItemResult,
    ArchitectureEntryListResult,
    ArchitectureEntryResult,
)
from modules.architecture.presentation.requests.architecture_entry_requests import (
    CreateArchitectureEntryRequest,
    SeoMetaRequest,
    UpdateArchitectureEntryRequest,
)
from modules.architecture.presentation.responses.architecture_entry_responses import (
    ArchitectureEntryListItemResponse,
    ArchitectureEntryListResponse,
    ArchitectureEntryResponse,
    ArchitectureRelatedEntryResponse,
    ArchitectureTechnologyResponse,
    SeoMetaResponse,
)
from shared.value_objects.seo_meta import SeoMeta


class ArchitecturePresentationMapper:
    @staticmethod
    def to_create_entry_command(
        request: CreateArchitectureEntryRequest,
        *,
        actor_id: UUID,
    ) -> CreateArchitectureEntryCommand:
        return CreateArchitectureEntryCommand(
            title=request.title,
            summary=request.summary,
            content=request.content,
            actor_id=actor_id,
            slug=request.slug,
            seo_meta=ArchitecturePresentationMapper._to_seo_meta(request.seo_meta),
            publish_at=request.publish_at,
            cover_media_id=request.cover_media_id,
            technologies=[
                ArchitectureTechnologyCommand(
                    technology_id=item.technology_id,
                    display_order=item.display_order,
                )
                for item in request.technologies
            ],
            related_entries=[
                ArchitectureRelatedEntryCommand(
                    related_entry_id=item.related_entry_id,
                    display_order=item.display_order,
                )
                for item in request.related_entries
            ],
        )

    @staticmethod
    def to_update_entry_command(
        architecture_entry_id: UUID,
        request: UpdateArchitectureEntryRequest,
        *,
        actor_id: UUID,
    ) -> UpdateArchitectureEntryCommand:
        return UpdateArchitectureEntryCommand(
            architecture_entry_id=architecture_entry_id,
            title=request.title,
            summary=request.summary,
            content=request.content,
            is_featured=request.is_featured,
            actor_id=actor_id,
            slug=request.slug,
            seo_meta=ArchitecturePresentationMapper._to_seo_meta(request.seo_meta),
            publish_at=request.publish_at,
            cover_media_id=request.cover_media_id,
            technologies=[
                ArchitectureTechnologyCommand(
                    technology_id=item.technology_id,
                    display_order=item.display_order,
                )
                for item in request.technologies
            ],
            related_entries=[
                ArchitectureRelatedEntryCommand(
                    related_entry_id=item.related_entry_id,
                    display_order=item.display_order,
                )
                for item in request.related_entries
            ],
        )

    @staticmethod
    def to_delete_entry_command(
        architecture_entry_id: UUID,
        *,
        actor_id: UUID,
    ) -> DeleteArchitectureEntryCommand:
        return DeleteArchitectureEntryCommand(
            architecture_entry_id=architecture_entry_id,
            actor_id=actor_id,
        )

    @staticmethod
    def to_publish_entry_command(
        architecture_entry_id: UUID,
        *,
        actor_id: UUID,
    ) -> PublishArchitectureEntryCommand:
        return PublishArchitectureEntryCommand(
            architecture_entry_id=architecture_entry_id,
            actor_id=actor_id,
        )

    @staticmethod
    def to_archive_entry_command(
        architecture_entry_id: UUID,
        *,
        actor_id: UUID,
    ) -> ArchiveArchitectureEntryCommand:
        return ArchiveArchitectureEntryCommand(
            architecture_entry_id=architecture_entry_id,
            actor_id=actor_id,
        )

    @staticmethod
    def to_entry_response(result: ArchitectureEntryResult) -> ArchitectureEntryResponse:
        return ArchitectureEntryResponse(
            architecture_entry_id=result.architecture_entry_id,
            title=result.title,
            slug=result.slug,
            summary=result.summary,
            content=result.content,
            publication_status=result.publication_status,
            is_featured=result.is_featured,
            publish_at=result.publish_at,
            seo_meta=SeoMetaResponse(
                title=result.seo_meta.title,
                description=result.seo_meta.description,
                keywords=result.seo_meta.keywords,
                og_image=result.seo_meta.og_image,
            ),
            cover_media_id=result.cover_media_id,
            technologies=[
                ArchitectureTechnologyResponse(
                    technology_id=item.technology_id,
                    display_order=item.display_order,
                )
                for item in result.technologies
            ],
            related_entries=[
                ArchitectureRelatedEntryResponse(
                    related_entry_id=item.related_entry_id,
                    display_order=item.display_order,
                )
                for item in result.related_entries
            ],
            created_by=result.created_by,
            updated_by=result.updated_by,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_entry_list_item_response(
        result: ArchitectureEntryListItemResult,
    ) -> ArchitectureEntryListItemResponse:
        return ArchitectureEntryListItemResponse(
            architecture_entry_id=result.architecture_entry_id,
            title=result.title,
            slug=result.slug,
            summary=result.summary,
            publication_status=result.publication_status,
            is_featured=result.is_featured,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_entry_list_response(
        result: ArchitectureEntryListResult,
    ) -> ArchitectureEntryListResponse:
        return ArchitectureEntryListResponse(
            items=[
                ArchitecturePresentationMapper.to_entry_list_item_response(item)
                for item in result.items
            ],
            page=result.page,
            page_size=result.page_size,
            total=result.total,
            pages=result.pages,
        )

    @staticmethod
    def _to_seo_meta(request: SeoMetaRequest | None) -> SeoMeta | None:
        if request is None:
            return None
        return SeoMeta(
            title=request.title,
            description=request.description,
            keywords=request.keywords,
            og_image=request.og_image,
        )
