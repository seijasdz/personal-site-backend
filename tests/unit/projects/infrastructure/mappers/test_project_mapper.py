from datetime import UTC, datetime
from uuid import uuid4

from tests.unit.projects.conftest import ProjectFactory

from core.uuid7 import uuid7
from modules.projects.domain.value_objects.project_related_project_link import (
    ProjectRelatedProjectLink,
)
from modules.projects.domain.value_objects.project_technology_link import (
    ProjectTechnologyLink,
)
from modules.projects.infrastructure.database.project_join_models import (
    ProjectRelatedProjectModel,
    ProjectTechnologyModel,
)
from modules.projects.infrastructure.mappers.project_mapper import ProjectMapper


def test_mapper_round_trip() -> None:
    project = ProjectFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    model = ProjectMapper.to_model(project)
    loaded = ProjectMapper.to_domain(
        model,
        technology_models=[],
        related_project_models=[],
        gallery_media_models=[],
    )

    assert loaded.id == project.id
    assert loaded.slug == project.slug
    assert loaded.publication_status == project.publication_status


def test_mapper_persists_technology_and_related_links() -> None:
    technology_id = uuid4()
    related_id = uuid4()
    project = ProjectFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        technologies=[
            ProjectTechnologyLink(technology_id=technology_id, display_order=0)
        ],
        related_projects=[
            ProjectRelatedProjectLink(related_project_id=related_id, display_order=0)
        ],
    )

    technology_models = ProjectMapper.to_technology_models(project)
    related_models = ProjectMapper.to_related_project_models(project)

    assert isinstance(technology_models[0], ProjectTechnologyModel)
    assert isinstance(related_models[0], ProjectRelatedProjectModel)


def test_mapper_applies_search_vector() -> None:
    project = ProjectFactory.create(
        id=uuid7(),
        title="Search Title",
        summary="Search Summary",
        description="Search Description",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    model = ProjectMapper.to_model(project)

    assert model.search_vector is not None
