from uuid import UUID

from modules.ai.application.commands.ai_showcase_entry_commands import (
    AiShowcaseRelatedEntryCommand,
    AiShowcaseTechnologyCommand,
    ArchiveAiShowcaseEntryCommand,
    CreateAiShowcaseEntryCommand,
    DeleteAiShowcaseEntryCommand,
    PublishAiShowcaseEntryCommand,
    UpdateAiShowcaseEntryCommand,
)
from modules.ai.application.dto.ai_showcase_entry_results import (
    AiShowcaseEntryListItemResult,
    AiShowcaseEntryListResult,
    AiShowcaseEntryResult,
)
from modules.ai.presentation.requests.ai_showcase_entry_requests import (
    CreateAiShowcaseEntryRequest,
    SeoMetaRequest,
    UpdateAiShowcaseEntryRequest,
)
from modules.ai.presentation.responses.ai_showcase_entry_responses import (
    AiShowcaseEntryListItemResponse,
    AiShowcaseEntryListResponse,
    AiShowcaseEntryResponse,
    AiShowcaseRelatedEntryResponse,
    AiShowcaseTechnologyResponse,
    SeoMetaResponse,
)
from shared.value_objects.seo_meta import SeoMeta


class AiShowcasePresentationMapper:
    @staticmethod
    def to_create_entry_command(
        request: CreateAiShowcaseEntryRequest,
        *,
        actor_id: UUID,
    ) -> CreateAiShowcaseEntryCommand:
        return CreateAiShowcaseEntryCommand(
            title=request.title,
            summary=request.summary,
            content=request.content,
            actor_id=actor_id,
            slug=request.slug,
            seo_meta=AiShowcasePresentationMapper._to_seo_meta(request.seo_meta),
            publish_at=request.publish_at,
            cover_media_id=request.cover_media_id,
            technologies=[
                AiShowcaseTechnologyCommand(
                    technology_id=item.technology_id,
                    display_order=item.display_order,
                )
                for item in request.technologies
            ],
            related_entries=[
                AiShowcaseRelatedEntryCommand(
                    related_entry_id=item.related_entry_id,
                    display_order=item.display_order,
                )
                for item in request.related_entries
            ],
        )

    @staticmethod
    def to_update_entry_command(
        ai_showcase_entry_id: UUID,
        request: UpdateAiShowcaseEntryRequest,
        *,
        actor_id: UUID,
    ) -> UpdateAiShowcaseEntryCommand:
        return UpdateAiShowcaseEntryCommand(
            ai_showcase_entry_id=ai_showcase_entry_id,
            title=request.title,
            summary=request.summary,
            content=request.content,
            is_featured=request.is_featured,
            actor_id=actor_id,
            slug=request.slug,
            seo_meta=AiShowcasePresentationMapper._to_seo_meta(request.seo_meta),
            publish_at=request.publish_at,
            cover_media_id=request.cover_media_id,
            technologies=[
                AiShowcaseTechnologyCommand(
                    technology_id=item.technology_id,
                    display_order=item.display_order,
                )
                for item in request.technologies
            ],
            related_entries=[
                AiShowcaseRelatedEntryCommand(
                    related_entry_id=item.related_entry_id,
                    display_order=item.display_order,
                )
                for item in request.related_entries
            ],
        )

    @staticmethod
    def to_delete_entry_command(
        ai_showcase_entry_id: UUID,
        *,
        actor_id: UUID,
    ) -> DeleteAiShowcaseEntryCommand:
        return DeleteAiShowcaseEntryCommand(
            ai_showcase_entry_id=ai_showcase_entry_id,
            actor_id=actor_id,
        )

    @staticmethod
    def to_publish_entry_command(
        ai_showcase_entry_id: UUID,
        *,
        actor_id: UUID,
    ) -> PublishAiShowcaseEntryCommand:
        return PublishAiShowcaseEntryCommand(
            ai_showcase_entry_id=ai_showcase_entry_id,
            actor_id=actor_id,
        )

    @staticmethod
    def to_archive_entry_command(
        ai_showcase_entry_id: UUID,
        *,
        actor_id: UUID,
    ) -> ArchiveAiShowcaseEntryCommand:
        return ArchiveAiShowcaseEntryCommand(
            ai_showcase_entry_id=ai_showcase_entry_id,
            actor_id=actor_id,
        )

    @staticmethod
    def to_entry_response(result: AiShowcaseEntryResult) -> AiShowcaseEntryResponse:
        return AiShowcaseEntryResponse(
            ai_showcase_entry_id=result.ai_showcase_entry_id,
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
                AiShowcaseTechnologyResponse(
                    technology_id=item.technology_id,
                    display_order=item.display_order,
                )
                for item in result.technologies
            ],
            related_entries=[
                AiShowcaseRelatedEntryResponse(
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
        result: AiShowcaseEntryListItemResult,
    ) -> AiShowcaseEntryListItemResponse:
        return AiShowcaseEntryListItemResponse(
            ai_showcase_entry_id=result.ai_showcase_entry_id,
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
        result: AiShowcaseEntryListResult,
    ) -> AiShowcaseEntryListResponse:
        return AiShowcaseEntryListResponse(
            items=[
                AiShowcasePresentationMapper.to_entry_list_item_response(item)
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
