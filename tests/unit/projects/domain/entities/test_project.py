from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from tests.unit.projects.conftest import ProjectFactory

from core.uuid7 import uuid7
from modules.projects.domain.entities.project import Project
from modules.projects.domain.exceptions.project_errors import (
    DuplicateProjectTechnologyError,
    DuplicateRelatedProjectError,
    InvalidProjectError,
    ProjectAlreadyDeletedError,
    SelfRelatedProjectError,
)
from modules.projects.domain.value_objects.project_link import ProjectLink
from modules.projects.domain.value_objects.project_metric import ProjectMetric
from modules.projects.domain.value_objects.project_related_project_link import (
    ProjectRelatedProjectLink,
)
from modules.projects.domain.value_objects.project_technology_link import (
    ProjectTechnologyLink,
)
from shared.domain.enums.project_type import ProjectType
from shared.domain.enums.publication_status import PublicationStatus


def test_project_create_defaults_to_draft() -> None:
    project = Project.create(
        id=uuid7(),
        title="Portfolio Platform",
        slug="portfolio-platform",
        summary="Summary",
        description="Description",
        project_type=ProjectType.PROFESSIONAL,
        created_by=uuid4(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    assert project.publication_status == PublicationStatus.DRAFT
    assert project.is_featured is False


def test_project_publish_transitions_to_published() -> None:
    project = ProjectFactory.create_draft()
    actor_id = uuid4()
    updated_at = datetime(2026, 1, 2, tzinfo=UTC)

    project.publish(updated_by=actor_id, updated_at=updated_at)

    assert project.publication_status == PublicationStatus.PUBLISHED
    assert project.updated_by == actor_id


def test_project_publish_rejects_already_published() -> None:
    project = ProjectFactory.create_published()

    with pytest.raises(InvalidProjectError, match="already published"):
        project.publish(updated_by=uuid4(), updated_at=datetime(2026, 1, 2, tzinfo=UTC))


def test_project_archive_requires_published_state() -> None:
    project = ProjectFactory.create_draft()

    with pytest.raises(InvalidProjectError, match="published"):
        project.archive(updated_by=uuid4(), updated_at=datetime(2026, 1, 2, tzinfo=UTC))


def test_project_archive_transitions_to_archived() -> None:
    project = ProjectFactory.create_published()
    actor_id = uuid4()
    updated_at = datetime(2026, 1, 2, tzinfo=UTC)

    project.archive(updated_by=actor_id, updated_at=updated_at)

    assert project.publication_status == PublicationStatus.ARCHIVED


def test_project_update_rejects_featured_when_not_published() -> None:
    project = ProjectFactory.create_draft()

    with pytest.raises(InvalidProjectError, match="Featured"):
        project.update(
            title=project.title,
            slug=project.slug,
            summary=project.summary,
            description=project.description,
            project_type=project.project_type,
            is_featured=True,
            updated_by=uuid4(),
            updated_at=datetime(2026, 1, 2, tzinfo=UTC),
            seo_meta=project.seo_meta,
        )


def test_project_rejects_duplicate_technologies() -> None:
    technology_id = uuid4()
    with pytest.raises(DuplicateProjectTechnologyError):
        ProjectFactory.create(
            technologies=[
                ProjectTechnologyLink(technology_id=technology_id, display_order=0),
                ProjectTechnologyLink(technology_id=technology_id, display_order=1),
            ]
        )


def test_project_rejects_self_related_reference() -> None:
    project_id = uuid7()
    with pytest.raises(SelfRelatedProjectError):
        ProjectFactory.create(
            id=project_id,
            related_projects=[
                ProjectRelatedProjectLink(
                    related_project_id=project_id,
                    display_order=0,
                )
            ],
        )


def test_project_rejects_duplicate_related_projects() -> None:
    related_id = uuid4()
    with pytest.raises(DuplicateRelatedProjectError):
        ProjectFactory.create(
            related_projects=[
                ProjectRelatedProjectLink(
                    related_project_id=related_id,
                    display_order=0,
                ),
                ProjectRelatedProjectLink(
                    related_project_id=related_id,
                    display_order=1,
                ),
            ],
        )


def test_project_rejects_publish_at_in_past() -> None:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    with pytest.raises(InvalidProjectError, match="publish_at"):
        Project.create(
            id=uuid7(),
            title="Portfolio Platform",
            slug="portfolio-platform",
            summary="Summary",
            description="Description",
            project_type=ProjectType.PROFESSIONAL,
            created_by=uuid4(),
            created_at=now,
            publish_at=now,
        )


def test_project_accepts_future_publish_at() -> None:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    project = Project.create(
        id=uuid7(),
        title="Portfolio Platform",
        slug="portfolio-platform",
        summary="Summary",
        description="Description",
        project_type=ProjectType.PROFESSIONAL,
        created_by=uuid4(),
        created_at=now,
        publish_at=now + timedelta(days=1),
    )

    assert project.publish_at is not None


def test_project_soft_delete_marks_deleted_at() -> None:
    project = ProjectFactory.create_draft()
    deleted_at = datetime(2026, 1, 3, tzinfo=UTC)
    actor_id = uuid4()

    project.soft_delete(at=deleted_at, deleted_by=actor_id)

    assert project.deleted_at == deleted_at


def test_deleted_project_cannot_be_updated() -> None:
    project = ProjectFactory.create(deleted_at=datetime(2026, 1, 3, tzinfo=UTC))

    with pytest.raises(ProjectAlreadyDeletedError):
        project.update(
            title=project.title,
            slug=project.slug,
            summary=project.summary,
            description=project.description,
            project_type=project.project_type,
            is_featured=False,
            updated_by=uuid4(),
            updated_at=datetime(2026, 1, 4, tzinfo=UTC),
            seo_meta=project.seo_meta,
        )


def test_project_normalizes_links_and_metrics() -> None:
    project = ProjectFactory.create(
        links=[
            ProjectLink(
                label=" GitHub ",
                url=" https://github.com ",
                type="github",
            )
        ],
        metrics=[ProjectMetric(label=" Latency ", value=" 40% ")],
    )

    assert project.links[0].label == "GitHub"
    assert project.links[0].type == "github"
    assert project.metrics[0].value == "40%"


def test_project_rejects_invalid_link_type() -> None:
    with pytest.raises(InvalidProjectError, match="Invalid project link type"):
        ProjectFactory.create(
            links=[
                ProjectLink(
                    label="GitHub",
                    url="https://github.com",
                    type="invalid-type",
                )
            ],
        )


def test_project_normalizes_snapshot_and_optional_text_fields() -> None:
    from modules.projects.domain.value_objects.project_snapshot_item import (
        ProjectSnapshotItem,
    )

    project = ProjectFactory.create(
        snapshot=[ProjectSnapshotItem(label=" Role ", value=" Lead Engineer ")],
        challenge="  Problem statement  ",
        architecture_notes="   ",
    )

    assert project.snapshot[0].label == "Role"
    assert project.snapshot[0].value == "Lead Engineer"
    assert project.challenge == "Problem statement"
    assert project.architecture_notes is None


def test_project_rejects_duplicate_gallery_media() -> None:
    from modules.projects.domain.exceptions.project_errors import (
        DuplicateProjectGalleryMediaError,
    )
    from modules.projects.domain.value_objects.project_gallery_media_link import (
        ProjectGalleryMediaLink,
    )

    media_id = uuid4()
    with pytest.raises(DuplicateProjectGalleryMediaError):
        ProjectFactory.create(
            gallery_media=[
                ProjectGalleryMediaLink(media_id=media_id, display_order=0),
                ProjectGalleryMediaLink(media_id=media_id, display_order=1),
            ],
        )
