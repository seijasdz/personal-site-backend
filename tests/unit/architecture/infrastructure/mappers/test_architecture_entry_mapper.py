from datetime import UTC, datetime
from uuid import uuid4

from tests.unit.architecture.conftest import ArchitectureEntryFactory

from core.uuid7 import uuid7
from modules.architecture.domain.value_objects.architecture_related_entry_link import (
    ArchitectureRelatedEntryLink,
)
from modules.architecture.domain.value_objects.architecture_technology_link import (
    ArchitectureTechnologyLink,
)
from modules.architecture.infrastructure.database.architecture_models import (
    ArchitectureEntryTechnologyModel,
    ArchitectureRelatedEntryModel,
)
from modules.architecture.infrastructure.mappers.architecture_entry_mapper import (
    ArchitectureEntryMapper,
)


def test_mapper_round_trip() -> None:
    entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    model = ArchitectureEntryMapper.to_model(entry)
    loaded = ArchitectureEntryMapper.to_domain(
        model,
        technology_models=[],
        related_entry_models=[],
    )

    assert loaded.id == entry.id
    assert loaded.slug == entry.slug
    assert loaded.publication_status == entry.publication_status


def test_mapper_persists_technology_and_related_links() -> None:
    technology_id = uuid4()
    related_id = uuid4()
    entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        technologies=[
            ArchitectureTechnologyLink(technology_id=technology_id, display_order=0)
        ],
        related_entries=[
            ArchitectureRelatedEntryLink(related_entry_id=related_id, display_order=0)
        ],
    )

    technology_models = ArchitectureEntryMapper.to_technology_models(entry)
    related_models = ArchitectureEntryMapper.to_related_entry_models(entry)

    assert isinstance(technology_models[0], ArchitectureEntryTechnologyModel)
    assert isinstance(related_models[0], ArchitectureRelatedEntryModel)


def test_mapper_applies_search_vector() -> None:
    entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        title="Search Title",
        summary="Search Summary",
        content="Search Content",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    model = ArchitectureEntryMapper.to_model(entry)

    assert model.search_vector is not None
