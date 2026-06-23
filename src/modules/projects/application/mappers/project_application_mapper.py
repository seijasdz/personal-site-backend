from modules.projects.application.commands.project_commands import (
    ProjectGalleryMediaCommand,
    ProjectLinkCommand,
    ProjectMetricCommand,
    ProjectRelatedProjectCommand,
    ProjectSnapshotCommand,
    ProjectTechnologyCommand,
)
from modules.projects.application.dto.project_results import (
    ProjectGalleryMediaResult,
    ProjectLinkResult,
    ProjectListItemResult,
    ProjectListResult,
    ProjectMetricResult,
    ProjectRelatedProjectResult,
    ProjectResult,
    ProjectSnapshotResult,
    ProjectTechnologyResult,
)
from modules.projects.domain.entities.project import Project
from modules.projects.domain.value_objects.project_gallery_media_link import (
    ProjectGalleryMediaLink,
)
from modules.projects.domain.value_objects.project_link import ProjectLink
from modules.projects.domain.value_objects.project_metric import ProjectMetric
from modules.projects.domain.value_objects.project_related_project_link import (
    ProjectRelatedProjectLink,
)
from modules.projects.domain.value_objects.project_snapshot_item import (
    ProjectSnapshotItem,
)
from modules.projects.domain.value_objects.project_technology_link import (
    ProjectTechnologyLink,
)
from shared.domain.enums.project_link_type import ProjectLinkType
from shared.value_objects.seo_meta import SeoMeta


class ProjectApplicationMapper:
    @staticmethod
    def to_project_result(project: Project) -> ProjectResult:
        return ProjectResult(
            project_id=project.id,
            title=project.title,
            slug=project.slug,
            summary=project.summary,
            description=project.description,
            project_type=project.project_type,
            publication_status=project.publication_status,
            is_featured=project.is_featured,
            publish_at=project.publish_at,
            seo_meta=project.seo_meta,
            cover_media_id=project.cover_media_id,
            links=[
                ProjectLinkResult(label=link.label, url=link.url, type=link.type)
                for link in project.links
            ],
            metrics=[
                ProjectMetricResult(label=metric.label, value=metric.value)
                for metric in project.metrics
            ],
            gallery_media=[
                ProjectGalleryMediaResult(
                    media_id=link.media_id,
                    display_order=link.display_order,
                )
                for link in project.gallery_media
            ],
            snapshot=[
                ProjectSnapshotResult(label=item.label, value=item.value)
                for item in project.snapshot
            ],
            challenge=project.challenge,
            solution=project.solution,
            outcome=project.outcome,
            architecture_notes=project.architecture_notes,
            technologies=[
                ProjectTechnologyResult(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in project.technologies
            ],
            related_projects=[
                ProjectRelatedProjectResult(
                    related_project_id=link.related_project_id,
                    display_order=link.display_order,
                )
                for link in project.related_projects
            ],
            created_by=project.created_by,
            updated_by=project.updated_by,
            created_at=project.created_at,
            updated_at=project.updated_at,
        )

    @staticmethod
    def to_list_item_result(project: Project) -> ProjectListItemResult:
        return ProjectListItemResult(
            project_id=project.id,
            title=project.title,
            slug=project.slug,
            summary=project.summary,
            project_type=project.project_type,
            publication_status=project.publication_status,
            is_featured=project.is_featured,
            created_at=project.created_at,
            updated_at=project.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[Project],
        page: int,
        page_size: int,
        total: int,
    ) -> ProjectListResult:
        pages = (total + page_size - 1) // page_size if total else 0
        return ProjectListResult(
            items=[
                ProjectApplicationMapper.to_list_item_result(project)
                for project in items
            ],
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )

    @staticmethod
    def to_link_commands(
        links: list[ProjectLinkCommand] | None,
    ) -> list[ProjectLink]:
        return [
            ProjectLink(
                label=link.label,
                url=link.url,
                type=_link_type_value(link.type),
            )
            for link in links or []
        ]

    @staticmethod
    def to_metric_commands(
        metrics: list[ProjectMetricCommand] | None,
    ) -> list[ProjectMetric]:
        return [
            ProjectMetric(label=metric.label, value=metric.value)
            for metric in metrics or []
        ]

    @staticmethod
    def to_snapshot_commands(
        snapshot: list[ProjectSnapshotCommand] | None,
    ) -> list[ProjectSnapshotItem]:
        return [
            ProjectSnapshotItem(label=item.label, value=item.value)
            for item in snapshot or []
        ]

    @staticmethod
    def to_gallery_media_links(
        gallery_media: list[ProjectGalleryMediaCommand] | None,
    ) -> list[ProjectGalleryMediaLink]:
        return [
            ProjectGalleryMediaLink(
                media_id=link.media_id,
                display_order=link.display_order,
            )
            for link in gallery_media or []
        ]

    @staticmethod
    def to_technology_links(
        technologies: list[ProjectTechnologyCommand] | None,
    ) -> list[ProjectTechnologyLink]:
        return [
            ProjectTechnologyLink(
                technology_id=link.technology_id,
                display_order=link.display_order,
            )
            for link in technologies or []
        ]

    @staticmethod
    def to_related_project_links(
        related_projects: list[ProjectRelatedProjectCommand] | None,
    ) -> list[ProjectRelatedProjectLink]:
        return [
            ProjectRelatedProjectLink(
                related_project_id=link.related_project_id,
                display_order=link.display_order,
            )
            for link in related_projects or []
        ]

    @staticmethod
    def resolve_seo_meta(seo_meta: SeoMeta | None) -> SeoMeta:
        return seo_meta or SeoMeta()


def _link_type_value(link_type: ProjectLinkType | str) -> str:
    if isinstance(link_type, ProjectLinkType):
        return link_type.value
    return link_type
