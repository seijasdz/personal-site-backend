from modules.projects.application.dto.public_project_results import (
    PublicProjectListResult,
    PublicProjectResult,
)
from modules.projects.presentation.public.responses.public_project_responses import (
    PublicProjectGalleryMediaResponse,
    PublicProjectLinkResponse,
    PublicProjectListItemResponse,
    PublicProjectListResponse,
    PublicProjectMetricResponse,
    PublicProjectResponse,
    PublicProjectSnapshotResponse,
    PublicProjectTechnologyResponse,
    SeoMetaResponse,
)
from modules.search.application.dto.discovery_results import RelatedContentListResult
from modules.search.presentation.public.responses.public_related_content_responses import (
    PublicRelatedContentListResponse,
    PublicRelatedContentResponse,
)


class PublicProjectPresentationMapper:
    @staticmethod
    def to_project_response(result: PublicProjectResult) -> PublicProjectResponse:
        return PublicProjectResponse(
            id=result.id,
            title=result.title,
            slug=result.slug,
            summary=result.summary,
            description=result.description,
            project_type=result.project_type,
            is_featured=result.is_featured,
            publish_at=result.publish_at,
            seo_meta=SeoMetaResponse(
                title=result.seo_meta.title,
                description=result.seo_meta.description,
                keywords=result.seo_meta.keywords,
                og_image=result.seo_meta.og_image,
            ),
            cover_media_id=result.cover_media_id,
            links=[
                PublicProjectLinkResponse(
                    label=link.label,
                    url=link.url,
                    type=link.type,
                )
                for link in result.links
            ],
            metrics=[
                PublicProjectMetricResponse(label=metric.label, value=metric.value)
                for metric in result.metrics
            ],
            gallery_media=[
                PublicProjectGalleryMediaResponse(
                    media_id=link.media_id,
                    display_order=link.display_order,
                )
                for link in result.gallery_media
            ],
            snapshot=[
                PublicProjectSnapshotResponse(label=item.label, value=item.value)
                for item in result.snapshot
            ],
            challenge=result.challenge,
            solution=result.solution,
            outcome=result.outcome,
            architecture_notes=result.architecture_notes,
            technologies=[
                PublicProjectTechnologyResponse(
                    technology_id=technology.technology_id,
                    display_order=technology.display_order,
                )
                for technology in result.technologies
            ],
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_list_response(result: PublicProjectListResult) -> PublicProjectListResponse:
        return PublicProjectListResponse(
            items=[
                PublicProjectListItemResponse(
                    id=item.id,
                    title=item.title,
                    slug=item.slug,
                    summary=item.summary,
                    project_type=item.project_type,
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
