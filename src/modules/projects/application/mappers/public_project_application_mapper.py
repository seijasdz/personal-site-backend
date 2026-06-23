from modules.projects.application.dto.public_project_results import (
    PublicProjectGalleryMediaResult,
    PublicProjectLinkResult,
    PublicProjectListItemResult,
    PublicProjectListResult,
    PublicProjectMetricResult,
    PublicProjectResult,
    PublicProjectSnapshotResult,
    PublicProjectTechnologyResult,
)
from modules.projects.domain.read_models.public_project_read_models import (
    PublicProjectDetailReadModel,
    PublicProjectListFilters,
    PublicProjectListItemReadModel,
)


class PublicProjectApplicationMapper:
    @staticmethod
    def to_detail_result(
        read_model: PublicProjectDetailReadModel,
    ) -> PublicProjectResult:
        return PublicProjectResult(
            id=read_model.id,
            title=read_model.title,
            slug=read_model.slug,
            summary=read_model.summary,
            description=read_model.description,
            project_type=read_model.project_type,
            is_featured=read_model.is_featured,
            publish_at=read_model.publish_at,
            seo_meta=read_model.seo_meta,
            cover_media_id=read_model.cover_media_id,
            links=[
                PublicProjectLinkResult(
                    label=link.label,
                    url=link.url,
                    type=link.type,
                )
                for link in read_model.links
            ],
            metrics=[
                PublicProjectMetricResult(label=metric.label, value=metric.value)
                for metric in read_model.metrics
            ],
            gallery_media=[
                PublicProjectGalleryMediaResult(
                    media_id=link.media_id,
                    display_order=link.display_order,
                )
                for link in read_model.gallery_media
            ],
            snapshot=[
                PublicProjectSnapshotResult(label=item.label, value=item.value)
                for item in read_model.snapshot
            ],
            challenge=read_model.challenge,
            solution=read_model.solution,
            outcome=read_model.outcome,
            architecture_notes=read_model.architecture_notes,
            technologies=[
                PublicProjectTechnologyResult(
                    technology_id=technology.technology_id,
                    display_order=technology.display_order,
                )
                for technology in read_model.technologies
            ],
            created_at=read_model.created_at,
            updated_at=read_model.updated_at,
        )

    @staticmethod
    def to_list_item_result(
        read_model: PublicProjectListItemReadModel,
    ) -> PublicProjectListItemResult:
        return PublicProjectListItemResult(
            id=read_model.id,
            title=read_model.title,
            slug=read_model.slug,
            summary=read_model.summary,
            project_type=read_model.project_type,
            is_featured=read_model.is_featured,
            cover_media_id=read_model.cover_media_id,
            created_at=read_model.created_at,
            updated_at=read_model.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[PublicProjectListItemReadModel],
        page: int,
        page_size: int,
        total: int,
    ) -> PublicProjectListResult:
        list_items = [
            PublicProjectApplicationMapper.to_list_item_result(item) for item in items
        ]
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return PublicProjectListResult(
            items=list_items,
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )

    @staticmethod
    def to_list_filters(
        *,
        featured: bool | None,
        project_type,
    ) -> PublicProjectListFilters:
        return PublicProjectListFilters(
            featured=featured,
            project_type=project_type,
        )
