from modules.architecture.application.dto.public_architecture_entry_results import (
    PublicArchitectureEntryListResult,
    PublicArchitectureEntryResult,
)
from modules.architecture.presentation.public.responses.public_architecture_entry_responses import (  # noqa: E501
    PublicArchitectureEntryListItemResponse,
    PublicArchitectureEntryListResponse,
    PublicArchitectureEntryResponse,
    PublicArchitectureTechnologyResponse,
    SeoMetaResponse,
)
from modules.search.application.dto.discovery_results import RelatedContentListResult
from modules.search.presentation.public.responses.public_related_content_responses import (
    PublicRelatedContentListResponse,
    PublicRelatedContentResponse,
)


class PublicArchitectureEntryPresentationMapper:
    @staticmethod
    def to_entry_response(
        result: PublicArchitectureEntryResult,
    ) -> PublicArchitectureEntryResponse:
        return PublicArchitectureEntryResponse(
            id=result.id,
            title=result.title,
            slug=result.slug,
            summary=result.summary,
            content=result.content,
            is_featured=result.is_featured,
            seo_meta=SeoMetaResponse(
                title=result.seo_meta.title,
                description=result.seo_meta.description,
                keywords=result.seo_meta.keywords,
                og_image=result.seo_meta.og_image,
            ),
            cover_media_id=result.cover_media_id,
            technologies=[
                PublicArchitectureTechnologyResponse(
                    technology_id=technology.technology_id,
                    display_order=technology.display_order,
                )
                for technology in result.technologies
            ],
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_list_response(
        result: PublicArchitectureEntryListResult,
    ) -> PublicArchitectureEntryListResponse:
        return PublicArchitectureEntryListResponse(
            items=[
                PublicArchitectureEntryListItemResponse(
                    id=item.id,
                    title=item.title,
                    slug=item.slug,
                    summary=item.summary,
                    is_featured=item.is_featured,
                    cover_media_id=item.cover_media_id,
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

    @staticmethod
    def to_related_content_response(
        result: RelatedContentListResult,
    ) -> PublicRelatedContentListResponse:
        return PublicRelatedContentListResponse(
            items=[
                PublicRelatedContentResponse(
                    id=item.id,
                    content_type=item.content_type,
                    title=item.title,
                    slug=item.slug,
                    score=item.score,
                    cover_media_id=item.cover_media_id,
                )
                for item in result.items
            ]
        )
