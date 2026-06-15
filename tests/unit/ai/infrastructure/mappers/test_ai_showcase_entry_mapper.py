from datetime import UTC, datetime
from uuid import uuid4

from tests.unit.ai.conftest import AiShowcaseEntryFactory

from core.uuid7 import uuid7
from modules.ai.domain.value_objects.ai_showcase_related_entry_link import (
    AiShowcaseRelatedEntryLink,
)
from modules.ai.domain.value_objects.ai_showcase_technology_link import (
    AiShowcaseTechnologyLink,
)
from modules.ai.infrastructure.database.ai_showcase_models import (
    AiShowcaseEntryTechnologyModel,
    AiShowcaseRelatedEntryModel,
)
from modules.ai.infrastructure.mappers.ai_showcase_entry_mapper import (
    AiShowcaseEntryMapper,
)


def test_mapper_round_trip() -> None:
    entry = AiShowcaseEntryFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    model = AiShowcaseEntryMapper.to_model(entry)
    loaded = AiShowcaseEntryMapper.to_domain(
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
    entry = AiShowcaseEntryFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        technologies=[
            AiShowcaseTechnologyLink(technology_id=technology_id, display_order=0)
        ],
        related_entries=[
            AiShowcaseRelatedEntryLink(related_entry_id=related_id, display_order=0)
        ],
    )

    technology_models = AiShowcaseEntryMapper.to_technology_models(entry)
    related_models = AiShowcaseEntryMapper.to_related_entry_models(entry)

    assert isinstance(technology_models[0], AiShowcaseEntryTechnologyModel)
    assert isinstance(related_models[0], AiShowcaseRelatedEntryModel)


def test_mapper_applies_search_vector() -> None:
    entry = AiShowcaseEntryFactory.create(
        id=uuid7(),
        title="Search Title",
        summary="Search Summary",
        content="Search Content",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    model = AiShowcaseEntryMapper.to_model(entry)

    assert model.search_vector is not None
