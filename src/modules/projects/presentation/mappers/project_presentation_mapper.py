from uuid import UUID

from modules.projects.application.commands.project_commands import (
    ArchiveProjectCommand,
    CreateProjectCommand,
    DeleteProjectCommand,
    ProjectGalleryMediaCommand,
    ProjectLinkCommand,
    ProjectMetricCommand,
    ProjectRelatedProjectCommand,
    ProjectSnapshotCommand,
    ProjectTechnologyCommand,
    PublishProjectCommand,
    UpdateProjectCommand,
)
from modules.projects.application.dto.project_results import (
    ProjectListItemResult,
    ProjectListResult,
    ProjectResult,
)
from modules.projects.presentation.requests.project_requests import (
    CreateProjectRequest,
    SeoMetaRequest,
    UpdateProjectRequest,
)
from modules.projects.presentation.responses.project_responses import (
    ProjectGalleryMediaResponse,
    ProjectLinkResponse,
    ProjectListItemResponse,
    ProjectListResponse,
    ProjectMetricResponse,
    ProjectRelatedProjectResponse,
    ProjectResponse,
    ProjectSnapshotResponse,
    ProjectTechnologyResponse,
    SeoMetaResponse,
)
from shared.value_objects.seo_meta import SeoMeta


class ProjectPresentationMapper:
    @staticmethod
    def to_create_command(
        request: CreateProjectRequest,
        *,
        actor_id: UUID,
    ) -> CreateProjectCommand:
        return CreateProjectCommand(
            title=request.title,
            summary=request.summary,
            description=request.description,
            project_type=request.project_type,
            actor_id=actor_id,
            slug=request.slug,
            publish_at=request.publish_at,
            seo_meta=_to_seo_meta(request.seo_meta),
            cover_media_id=request.cover_media_id,
            links=[
                ProjectLinkCommand(label=link.label, url=link.url, type=link.type)
                for link in request.links
            ],
            metrics=[
                ProjectMetricCommand(label=metric.label, value=metric.value)
                for metric in request.metrics
            ],
            gallery_media=[
                ProjectGalleryMediaCommand(
                    media_id=link.media_id,
                    display_order=link.display_order,
                )
                for link in request.gallery_media
            ],
            snapshot=[
                ProjectSnapshotCommand(label=item.label, value=item.value)
                for item in request.snapshot
            ],
            challenge=request.challenge,
            solution=request.solution,
            outcome=request.outcome,
            architecture_notes=request.architecture_notes,
            technologies=[
                ProjectTechnologyCommand(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in request.technologies
            ],
            related_projects=[
                ProjectRelatedProjectCommand(
                    related_project_id=link.related_project_id,
                    display_order=link.display_order,
                )
                for link in request.related_projects
            ],
        )

    @staticmethod
    def to_update_command(
        project_id: UUID,
        request: UpdateProjectRequest,
        *,
        actor_id: UUID,
    ) -> UpdateProjectCommand:
        return UpdateProjectCommand(
            project_id=project_id,
            title=request.title,
            summary=request.summary,
            description=request.description,
            project_type=request.project_type,
            is_featured=request.is_featured,
            actor_id=actor_id,
            slug=request.slug,
            publish_at=request.publish_at,
            seo_meta=_to_seo_meta(request.seo_meta),
            cover_media_id=request.cover_media_id,
            links=[
                ProjectLinkCommand(label=link.label, url=link.url, type=link.type)
                for link in request.links
            ],
            metrics=[
                ProjectMetricCommand(label=metric.label, value=metric.value)
                for metric in request.metrics
            ],
            gallery_media=[
                ProjectGalleryMediaCommand(
                    media_id=link.media_id,
                    display_order=link.display_order,
                )
                for link in request.gallery_media
            ],
            snapshot=[
                ProjectSnapshotCommand(label=item.label, value=item.value)
                for item in request.snapshot
            ],
            challenge=request.challenge,
            solution=request.solution,
            outcome=request.outcome,
            architecture_notes=request.architecture_notes,
            technologies=[
                ProjectTechnologyCommand(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in request.technologies
            ],
            related_projects=[
                ProjectRelatedProjectCommand(
                    related_project_id=link.related_project_id,
                    display_order=link.display_order,
                )
                for link in request.related_projects
            ],
        )

    @staticmethod
    def to_delete_command(project_id: UUID, *, actor_id: UUID) -> DeleteProjectCommand:
        return DeleteProjectCommand(project_id=project_id, actor_id=actor_id)

    @staticmethod
    def to_publish_command(
        project_id: UUID,
        *,
        actor_id: UUID,
    ) -> PublishProjectCommand:
        return PublishProjectCommand(project_id=project_id, actor_id=actor_id)

    @staticmethod
    def to_archive_command(
        project_id: UUID,
        *,
        actor_id: UUID,
    ) -> ArchiveProjectCommand:
        return ArchiveProjectCommand(project_id=project_id, actor_id=actor_id)

    @staticmethod
    def to_project_response(result: ProjectResult) -> ProjectResponse:
        return ProjectResponse(
            project_id=result.project_id,
            title=result.title,
            slug=result.slug,
            summary=result.summary,
            description=result.description,
            project_type=result.project_type,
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
            links=[
                ProjectLinkResponse(label=link.label, url=link.url, type=link.type)
                for link in result.links
            ],
            metrics=[
                ProjectMetricResponse(label=metric.label, value=metric.value)
                for metric in result.metrics
            ],
            gallery_media=[
                ProjectGalleryMediaResponse(
                    media_id=link.media_id,
                    display_order=link.display_order,
                )
                for link in result.gallery_media
            ],
            snapshot=[
                ProjectSnapshotResponse(label=item.label, value=item.value)
                for item in result.snapshot
            ],
            challenge=result.challenge,
            solution=result.solution,
            outcome=result.outcome,
            architecture_notes=result.architecture_notes,
            technologies=[
                ProjectTechnologyResponse(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in result.technologies
            ],
            related_projects=[
                ProjectRelatedProjectResponse(
                    related_project_id=link.related_project_id,
                    display_order=link.display_order,
                )
                for link in result.related_projects
            ],
            created_by=result.created_by,
            updated_by=result.updated_by,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_list_response(result: ProjectListResult) -> ProjectListResponse:
        return ProjectListResponse(
            items=[
                ProjectPresentationMapper.to_list_item_response(item)
                for item in result.items
            ],
            page=result.page,
            page_size=result.page_size,
            total=result.total,
            pages=result.pages,
        )

    @staticmethod
    def to_list_item_response(item: ProjectListItemResult) -> ProjectListItemResponse:
        return ProjectListItemResponse(
            project_id=item.project_id,
            title=item.title,
            slug=item.slug,
            summary=item.summary,
            project_type=item.project_type,
            publication_status=item.publication_status,
            is_featured=item.is_featured,
            created_at=item.created_at,
            updated_at=item.updated_at,
        )


def _to_seo_meta(request: SeoMetaRequest | None) -> SeoMeta:
    if request is None:
        return SeoMeta()
    return SeoMeta(
        title=request.title,
        description=request.description,
        keywords=request.keywords,
        og_image=request.og_image,
    )
