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
from modules.projects.infrastructure.database.project_join_models import (
    ProjectGalleryMediaModel,
    ProjectRelatedProjectModel,
    ProjectTechnologyModel,
)
from modules.projects.infrastructure.database.project_model import ProjectModel
from shared.value_objects.seo_meta import SeoMeta


class ProjectMapper:
    @staticmethod
    def to_domain(
        model: ProjectModel,
        *,
        technology_models: list[ProjectTechnologyModel],
        related_project_models: list[ProjectRelatedProjectModel],
        gallery_media_models: list[ProjectGalleryMediaModel],
    ) -> Project:
        technologies = sorted(technology_models, key=lambda item: item.display_order)
        related_projects = sorted(
            related_project_models,
            key=lambda item: item.display_order,
        )
        gallery_media = sorted(
            gallery_media_models,
            key=lambda item: item.display_order,
        )
        seo_meta_data = model.seo_meta or {}
        return Project(
            id=model.id,
            title=model.title,
            slug=model.slug,
            summary=model.summary,
            description=model.description,
            project_type=model.project_type,
            publication_status=model.publication_status,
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
                ProjectLink(
                    label=link["label"],
                    url=link["url"],
                    type=link["type"],
                )
                for link in model.links or []
            ],
            metrics=[
                ProjectMetric(label=metric["label"], value=metric["value"])
                for metric in model.metrics or []
            ],
            gallery_media=[
                ProjectGalleryMediaLink(
                    media_id=link.media_id,
                    display_order=link.display_order,
                )
                for link in gallery_media
            ],
            snapshot=[
                ProjectSnapshotItem(label=item["label"], value=item["value"])
                for item in model.snapshot or []
            ],
            challenge=model.challenge,
            solution=model.solution,
            outcome=model.outcome,
            architecture_notes=model.architecture_notes,
            technologies=[
                ProjectTechnologyLink(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in technologies
            ],
            related_projects=[
                ProjectRelatedProjectLink(
                    related_project_id=link.related_project_id,
                    display_order=link.display_order,
                )
                for link in related_projects
            ],
            created_by=model.created_by,
            updated_by=model.updated_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
            deleted_at=model.deleted_at,
        )

    @staticmethod
    def to_model(entity: Project) -> ProjectModel:
        model = ProjectModel(
            id=entity.id,
            title=entity.title,
            slug=entity.slug,
            summary=entity.summary,
            description=entity.description,
            project_type=entity.project_type,
            publication_status=entity.publication_status,
            is_featured=entity.is_featured,
            publish_at=entity.publish_at,
            seo_meta=_seo_meta_to_dict(entity.seo_meta),
            cover_media_id=entity.cover_media_id,
            links=_links_to_dict(entity.links),
            metrics=_metrics_to_dict(entity.metrics),
            snapshot=_snapshot_to_dict(entity.snapshot),
            challenge=entity.challenge,
            solution=entity.solution,
            outcome=entity.outcome,
            architecture_notes=entity.architecture_notes,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            deleted_at=entity.deleted_at,
        )
        ProjectMapper.apply_search_vector(model)
        return model

    @staticmethod
    def update_model(model: ProjectModel, entity: Project) -> None:
        model.title = entity.title
        model.slug = entity.slug
        model.summary = entity.summary
        model.description = entity.description
        model.project_type = entity.project_type
        model.publication_status = entity.publication_status
        model.is_featured = entity.is_featured
        model.publish_at = entity.publish_at
        model.seo_meta = _seo_meta_to_dict(entity.seo_meta)
        model.cover_media_id = entity.cover_media_id
        model.links = _links_to_dict(entity.links)
        model.metrics = _metrics_to_dict(entity.metrics)
        model.snapshot = _snapshot_to_dict(entity.snapshot)
        model.challenge = entity.challenge
        model.solution = entity.solution
        model.outcome = entity.outcome
        model.architecture_notes = entity.architecture_notes
        model.updated_by = entity.updated_by
        model.updated_at = entity.updated_at
        model.deleted_at = entity.deleted_at
        ProjectMapper.apply_search_vector(model)

    @staticmethod
    def apply_search_vector(model: ProjectModel) -> None:
        from sqlalchemy import func

        search_text = " ".join(
            part
            for part in (
                model.title,
                model.summary,
                model.description,
                model.challenge,
                model.solution,
                model.outcome,
                model.architecture_notes,
            )
            if part
        )
        model.search_vector = func.to_tsvector("english", search_text)

    @staticmethod
    def to_technology_models(entity: Project) -> list[ProjectTechnologyModel]:
        return [
            ProjectTechnologyModel(
                project_id=entity.id,
                technology_id=link.technology_id,
                display_order=link.display_order,
            )
            for link in entity.technologies
        ]

    @staticmethod
    def to_related_project_models(
        entity: Project,
    ) -> list[ProjectRelatedProjectModel]:
        return [
            ProjectRelatedProjectModel(
                project_id=entity.id,
                related_project_id=link.related_project_id,
                display_order=link.display_order,
            )
            for link in entity.related_projects
        ]

    @staticmethod
    def to_gallery_media_models(entity: Project) -> list[ProjectGalleryMediaModel]:
        return [
            ProjectGalleryMediaModel(
                project_id=entity.id,
                media_id=link.media_id,
                display_order=link.display_order,
            )
            for link in entity.gallery_media
        ]


def _seo_meta_to_dict(seo_meta: SeoMeta) -> dict[str, str]:
    return {
        "title": seo_meta.title,
        "description": seo_meta.description,
        "keywords": seo_meta.keywords,
        "og_image": seo_meta.og_image,
    }


def _links_to_dict(links: list[ProjectLink]) -> list[dict[str, str]]:
    return [{"label": link.label, "url": link.url, "type": link.type} for link in links]


def _metrics_to_dict(metrics: list[ProjectMetric]) -> list[dict[str, str]]:
    return [{"label": metric.label, "value": metric.value} for metric in metrics]


def _snapshot_to_dict(snapshot: list[ProjectSnapshotItem]) -> list[dict[str, str]]:
    return [{"label": item.label, "value": item.value} for item in snapshot]
