from modules.projects.domain.read_models.public_project_read_models import (
    PublicProjectDetailReadModel,
    PublicProjectGalleryMediaReadModel,
    PublicProjectLinkReadModel,
    PublicProjectListItemReadModel,
    PublicProjectMetricReadModel,
    PublicProjectSnapshotReadModel,
    PublicProjectTechnologyReadModel,
)
from modules.projects.infrastructure.database.project_join_models import (
    ProjectGalleryMediaModel,
    ProjectTechnologyModel,
)
from modules.projects.infrastructure.database.project_model import ProjectModel
from shared.value_objects.seo_meta import SeoMeta


def map_list_item_model(model: ProjectModel) -> PublicProjectListItemReadModel:
    return PublicProjectListItemReadModel(
        id=model.id,
        title=model.title,
        slug=model.slug,
        summary=model.summary,
        project_type=model.project_type,
        is_featured=model.is_featured,
        cover_media_id=model.cover_media_id,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def map_detail_model(
    model: ProjectModel,
    *,
    technology_models: list[ProjectTechnologyModel],
    gallery_media_models: list[ProjectGalleryMediaModel],
) -> PublicProjectDetailReadModel:
    seo_meta_data = model.seo_meta or {}
    return PublicProjectDetailReadModel(
        id=model.id,
        title=model.title,
        slug=model.slug,
        summary=model.summary,
        description=model.description,
        project_type=model.project_type,
        is_featured=model.is_featured,
        publish_at=model.publish_at,
        seo_meta=SeoMeta(
            title=seo_meta_data.get("title", ""),
            description=seo_meta_data.get("description", ""),
            keywords=seo_meta_data.get("keywords", ""),
            og_image=seo_meta_data.get("og_image", ""),
        ),
        cover_media_id=model.cover_media_id,
        links=[
            PublicProjectLinkReadModel(
                label=link["label"],
                url=link["url"],
                type=link["type"],
            )
            for link in model.links or []
        ],
        metrics=[
            PublicProjectMetricReadModel(
                label=metric["label"],
                value=metric["value"],
            )
            for metric in model.metrics or []
        ],
        gallery_media=[
            PublicProjectGalleryMediaReadModel(
                media_id=link.media_id,
                display_order=link.display_order,
            )
            for link in sorted(
                gallery_media_models,
                key=lambda item: item.display_order,
            )
        ],
        snapshot=[
            PublicProjectSnapshotReadModel(
                label=item["label"],
                value=item["value"],
            )
            for item in model.snapshot or []
        ],
        challenge=model.challenge,
        solution=model.solution,
        outcome=model.outcome,
        architecture_notes=model.architecture_notes,
        technologies=[
            PublicProjectTechnologyReadModel(
                technology_id=technology.technology_id,
                display_order=technology.display_order,
            )
            for technology in technology_models
        ],
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
