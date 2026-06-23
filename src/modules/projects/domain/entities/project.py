from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modules.projects.domain.exceptions.project_errors import (
    DuplicateProjectGalleryMediaError,
    DuplicateProjectTechnologyError,
    DuplicateRelatedProjectError,
    InvalidProjectError,
    ProjectAlreadyDeletedError,
    SelfRelatedProjectError,
)
from modules.projects.domain.value_objects.project_gallery_media_link import (
    ProjectGalleryMediaLink,
)
from modules.projects.domain.value_objects.project_link import ProjectLink
from modules.projects.domain.value_objects.project_metric import ProjectMetric
from modules.projects.domain.value_objects.project_related_project_link import (
    ProjectRelatedProjectLink,
)
from modules.projects.domain.value_objects.project_snapshot_item import ProjectSnapshotItem
from modules.projects.domain.value_objects.project_technology_link import (
    ProjectTechnologyLink,
)
from shared.domain.enums.project_link_type import ProjectLinkType
from shared.domain.enums.project_type import ProjectType
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


class Project:
    def __init__(
        self,
        *,
        id: UUID,
        title: str,
        slug: str,
        summary: str,
        description: str,
        project_type: ProjectType,
        publication_status: PublicationStatus,
        is_featured: bool,
        publish_at: datetime | None,
        seo_meta: SeoMeta,
        cover_media_id: UUID | None,
        links: list[ProjectLink],
        metrics: list[ProjectMetric],
        gallery_media: list[ProjectGalleryMediaLink],
        snapshot: list[ProjectSnapshotItem],
        challenge: str | None,
        solution: str | None,
        outcome: str | None,
        architecture_notes: str | None,
        technologies: list[ProjectTechnologyLink],
        related_projects: list[ProjectRelatedProjectLink],
        created_by: UUID,
        updated_by: UUID,
        created_at: datetime,
        updated_at: datetime,
        deleted_at: datetime | None,
    ) -> None:
        self._id = id
        self._title = _normalize_required_text(title, "title")
        self._slug = _normalize_required_text(slug, "slug")
        self._summary = _normalize_required_text(summary, "summary")
        self._description = _normalize_required_text(description, "description")
        self._project_type = project_type
        self._publication_status = publication_status
        self._is_featured = is_featured
        self._publish_at = publish_at
        self._seo_meta = seo_meta
        self._cover_media_id = cover_media_id
        self._links = _normalize_links(links)
        self._metrics = _normalize_metrics(metrics)
        self._gallery_media = _normalize_gallery_media(gallery_media)
        self._snapshot = _normalize_snapshot(snapshot)
        self._challenge = _normalize_optional_text(challenge)
        self._solution = _normalize_optional_text(solution)
        self._outcome = _normalize_optional_text(outcome)
        self._architecture_notes = _normalize_optional_text(architecture_notes)
        self._technologies = _normalize_technologies(technologies)
        self._related_projects = _normalize_related_projects(id, related_projects)
        self._created_by = created_by
        self._updated_by = updated_by
        self._created_at = created_at
        self._updated_at = updated_at
        self._deleted_at = deleted_at
        _validate_featured_state(is_featured, publication_status)

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        title: str,
        slug: str,
        summary: str,
        description: str,
        project_type: ProjectType,
        created_by: UUID,
        created_at: datetime,
        seo_meta: SeoMeta | None = None,
        publish_at: datetime | None = None,
        cover_media_id: UUID | None = None,
        links: list[ProjectLink] | None = None,
        metrics: list[ProjectMetric] | None = None,
        gallery_media: list[ProjectGalleryMediaLink] | None = None,
        snapshot: list[ProjectSnapshotItem] | None = None,
        challenge: str | None = None,
        solution: str | None = None,
        outcome: str | None = None,
        architecture_notes: str | None = None,
        technologies: list[ProjectTechnologyLink] | None = None,
        related_projects: list[ProjectRelatedProjectLink] | None = None,
    ) -> Project:
        if publish_at is not None:
            _validate_publish_at(publish_at, reference_time=created_at)

        return cls(
            id=id,
            title=title,
            slug=slug,
            summary=summary,
            description=description,
            project_type=project_type,
            publication_status=PublicationStatus.DRAFT,
            is_featured=False,
            publish_at=publish_at,
            seo_meta=seo_meta or SeoMeta(),
            cover_media_id=cover_media_id,
            links=links or [],
            metrics=metrics or [],
            gallery_media=gallery_media or [],
            snapshot=snapshot or [],
            challenge=challenge,
            solution=solution,
            outcome=outcome,
            architecture_notes=architecture_notes,
            technologies=technologies or [],
            related_projects=related_projects or [],
            created_by=created_by,
            updated_by=created_by,
            created_at=created_at,
            updated_at=created_at,
            deleted_at=None,
        )

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def title(self) -> str:
        return self._title

    @property
    def slug(self) -> str:
        return self._slug

    @property
    def summary(self) -> str:
        return self._summary

    @property
    def description(self) -> str:
        return self._description

    @property
    def project_type(self) -> ProjectType:
        return self._project_type

    @property
    def publication_status(self) -> PublicationStatus:
        return self._publication_status

    @property
    def is_featured(self) -> bool:
        return self._is_featured

    @property
    def publish_at(self) -> datetime | None:
        return self._publish_at

    @property
    def seo_meta(self) -> SeoMeta:
        return self._seo_meta

    @property
    def cover_media_id(self) -> UUID | None:
        return self._cover_media_id

    @property
    def links(self) -> list[ProjectLink]:
        return list(self._links)

    @property
    def metrics(self) -> list[ProjectMetric]:
        return list(self._metrics)

    @property
    def gallery_media(self) -> list[ProjectGalleryMediaLink]:
        return list(self._gallery_media)

    @property
    def snapshot(self) -> list[ProjectSnapshotItem]:
        return list(self._snapshot)

    @property
    def challenge(self) -> str | None:
        return self._challenge

    @property
    def solution(self) -> str | None:
        return self._solution

    @property
    def outcome(self) -> str | None:
        return self._outcome

    @property
    def architecture_notes(self) -> str | None:
        return self._architecture_notes

    @property
    def technologies(self) -> list[ProjectTechnologyLink]:
        return list(self._technologies)

    @property
    def related_projects(self) -> list[ProjectRelatedProjectLink]:
        return list(self._related_projects)

    @property
    def created_by(self) -> UUID:
        return self._created_by

    @property
    def updated_by(self) -> UUID:
        return self._updated_by

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    @property
    def deleted_at(self) -> datetime | None:
        return self._deleted_at

    @property
    def is_deleted(self) -> bool:
        return self._deleted_at is not None

    def update(
        self,
        *,
        title: str,
        slug: str,
        summary: str,
        description: str,
        project_type: ProjectType,
        is_featured: bool,
        updated_by: UUID,
        updated_at: datetime,
        seo_meta: SeoMeta,
        publish_at: datetime | None = None,
        cover_media_id: UUID | None = None,
        links: list[ProjectLink] | None = None,
        metrics: list[ProjectMetric] | None = None,
        gallery_media: list[ProjectGalleryMediaLink] | None = None,
        snapshot: list[ProjectSnapshotItem] | None = None,
        challenge: str | None = None,
        solution: str | None = None,
        outcome: str | None = None,
        architecture_notes: str | None = None,
        technologies: list[ProjectTechnologyLink] | None = None,
        related_projects: list[ProjectRelatedProjectLink] | None = None,
    ) -> None:
        if self._deleted_at is not None:
            raise ProjectAlreadyDeletedError("Deleted projects cannot be updated.")

        if publish_at is not None:
            _validate_publish_at(publish_at, reference_time=updated_at)

        next_status = self._publication_status
        if next_status == PublicationStatus.PUBLISHED:
            _validate_publishable_content(title=title, slug=slug, summary=summary)

        _validate_featured_state(is_featured, next_status)

        self._title = _normalize_required_text(title, "title")
        self._slug = _normalize_required_text(slug, "slug")
        self._summary = _normalize_required_text(summary, "summary")
        self._description = _normalize_required_text(description, "description")
        self._project_type = project_type
        self._is_featured = is_featured
        self._publish_at = publish_at
        self._seo_meta = seo_meta
        self._cover_media_id = cover_media_id
        self._links = _normalize_links(links or [])
        self._metrics = _normalize_metrics(metrics or [])
        self._gallery_media = _normalize_gallery_media(gallery_media or [])
        self._snapshot = _normalize_snapshot(snapshot or [])
        self._challenge = _normalize_optional_text(challenge)
        self._solution = _normalize_optional_text(solution)
        self._outcome = _normalize_optional_text(outcome)
        self._architecture_notes = _normalize_optional_text(architecture_notes)
        self._technologies = _normalize_technologies(technologies or [])
        self._related_projects = _normalize_related_projects(
            self._id,
            related_projects or [],
        )
        self._updated_by = updated_by
        self._updated_at = updated_at

    def publish(self, *, updated_by: UUID, updated_at: datetime) -> None:
        if self._deleted_at is not None:
            raise ProjectAlreadyDeletedError("Deleted projects cannot be published.")

        if self._publication_status == PublicationStatus.PUBLISHED:
            raise InvalidProjectError("Project is already published.")

        if self._publication_status == PublicationStatus.ARCHIVED:
            raise InvalidProjectError("Archived projects cannot be published.")

        _validate_publishable_content(
            title=self._title,
            slug=self._slug,
            summary=self._summary,
        )

        self._publication_status = PublicationStatus.PUBLISHED
        self._updated_by = updated_by
        self._updated_at = updated_at

    def archive(self, *, updated_by: UUID, updated_at: datetime) -> None:
        if self._deleted_at is not None:
            raise ProjectAlreadyDeletedError("Deleted projects cannot be archived.")

        if self._publication_status != PublicationStatus.PUBLISHED:
            raise InvalidProjectError("Only published projects can be archived.")

        self._publication_status = PublicationStatus.ARCHIVED
        self._updated_by = updated_by
        self._updated_at = updated_at

    def soft_delete(self, *, at: datetime, deleted_by: UUID) -> None:
        if self._deleted_at is not None:
            raise ProjectAlreadyDeletedError("Project is already deleted.")
        self._deleted_at = at
        self._updated_by = deleted_by
        self._updated_at = at


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidProjectError(f"{field_name} must not be empty.")
    return normalized


def _normalize_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    return normalized or None


def _normalize_links(links: list[ProjectLink]) -> list[ProjectLink]:
    normalized: list[ProjectLink] = []
    for link in links:
        label = link.label.strip()
        url = link.url.strip()
        link_type = _normalize_link_type(link.type)
        if not label or not url:
            raise InvalidProjectError(
                "Project link label and url must not be empty."
            )
        normalized.append(ProjectLink(label=label, url=url, type=link_type))
    return normalized


def _normalize_link_type(value: str) -> str:
    normalized = value.strip()
    try:
        return ProjectLinkType(normalized).value
    except ValueError as error:
        allowed = ", ".join(member.value for member in ProjectLinkType)
        raise InvalidProjectError(
            f"Invalid project link type: {normalized!r}. Allowed values: {allowed}."
        ) from error


def _normalize_metrics(metrics: list[ProjectMetric]) -> list[ProjectMetric]:
    normalized: list[ProjectMetric] = []
    for metric in metrics:
        label = metric.label.strip()
        value = metric.value.strip()
        if not label or not value:
            raise InvalidProjectError(
                "Project metric label and value must not be empty."
            )
        normalized.append(ProjectMetric(label=label, value=value))
    return normalized


def _normalize_snapshot(snapshot: list[ProjectSnapshotItem]) -> list[ProjectSnapshotItem]:
    normalized: list[ProjectSnapshotItem] = []
    for item in snapshot:
        label = item.label.strip()
        value = item.value.strip()
        if not label or not value:
            raise InvalidProjectError(
                "Project snapshot label and value must not be empty."
            )
        normalized.append(ProjectSnapshotItem(label=label, value=value))
    return normalized


def _normalize_gallery_media(
    gallery_media: list[ProjectGalleryMediaLink],
) -> list[ProjectGalleryMediaLink]:
    seen: set[UUID] = set()
    for link in gallery_media:
        if link.media_id in seen:
            raise DuplicateProjectGalleryMediaError(
                "Duplicate gallery media assignments are not allowed."
            )
        seen.add(link.media_id)
    return list(gallery_media)


def _normalize_technologies(
    technologies: list[ProjectTechnologyLink],
) -> list[ProjectTechnologyLink]:
    seen: set[UUID] = set()
    for link in technologies:
        if link.technology_id in seen:
            raise DuplicateProjectTechnologyError(
                "Duplicate technology assignments are not allowed."
            )
        seen.add(link.technology_id)
    return list(technologies)


def _normalize_related_projects(
    project_id: UUID,
    related_projects: list[ProjectRelatedProjectLink],
) -> list[ProjectRelatedProjectLink]:
    seen: set[UUID] = set()
    for link in related_projects:
        if link.related_project_id == project_id:
            raise SelfRelatedProjectError(
                "A project cannot reference itself as related."
            )
        if link.related_project_id in seen:
            raise DuplicateRelatedProjectError(
                "Duplicate related project assignments are not allowed."
            )
        seen.add(link.related_project_id)
    return list(related_projects)


def _validate_publishable_content(*, title: str, slug: str, summary: str) -> None:
    for field_name, value in (
        ("title", title),
        ("slug", slug),
        ("summary", summary),
    ):
        if not value.strip():
            raise InvalidProjectError(
                f"Published projects must have a non-empty {field_name}."
            )


def _validate_featured_state(
    is_featured: bool,
    publication_status: PublicationStatus,
) -> None:
    if is_featured and publication_status != PublicationStatus.PUBLISHED:
        raise InvalidProjectError("Featured projects must already be published.")


def _validate_publish_at(publish_at: datetime, *, reference_time: datetime) -> None:
    if publish_at <= reference_time:
        raise InvalidProjectError("publish_at must be in the future.")
