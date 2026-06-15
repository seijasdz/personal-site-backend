from datetime import UTC, datetime
from uuid import uuid4

import pytest
from tests.unit.ai.conftest import AiShowcaseEntryFactory

from core.uuid7 import uuid7
from modules.ai.domain.entities.ai_showcase_entry import AiShowcaseEntry
from modules.ai.domain.exceptions.ai_showcase_errors import (
    AiShowcaseEntryAlreadyDeletedError,
    DuplicateAiShowcaseTechnologyError,
    DuplicateRelatedAiShowcaseEntryError,
    InvalidAiShowcaseEntryError,
    SelfRelatedAiShowcaseEntryError,
)
from modules.ai.domain.value_objects.ai_showcase_related_entry_link import (
    AiShowcaseRelatedEntryLink,
)
from modules.ai.domain.value_objects.ai_showcase_technology_link import (
    AiShowcaseTechnologyLink,
)
from shared.domain.enums.publication_status import PublicationStatus


def test_ai_showcase_entry_create_defaults_to_draft() -> None:
    entry = AiShowcaseEntry.create(
        id=uuid7(),
        title="AI Demo",
        slug="system-design",
        summary="Summary",
        content="Content",
        created_by=uuid4(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    assert entry.publication_status == PublicationStatus.DRAFT
    assert entry.is_featured is False


def test_ai_showcase_entry_publish_transitions_to_published() -> None:
    entry = AiShowcaseEntryFactory.create_draft()
    actor_id = uuid4()
    updated_at = datetime(2026, 1, 2, tzinfo=UTC)

    entry.publish(updated_by=actor_id, updated_at=updated_at)

    assert entry.publication_status == PublicationStatus.PUBLISHED
    assert entry.updated_by == actor_id


def test_ai_showcase_entry_publish_rejects_already_published() -> None:
    entry = AiShowcaseEntryFactory.create_published()

    with pytest.raises(InvalidAiShowcaseEntryError, match="already published"):
        entry.publish(updated_by=uuid4(), updated_at=datetime(2026, 1, 2, tzinfo=UTC))


def test_ai_showcase_entry_archive_requires_published_state() -> None:
    entry = AiShowcaseEntryFactory.create_draft()

    with pytest.raises(InvalidAiShowcaseEntryError, match="published"):
        entry.archive(updated_by=uuid4(), updated_at=datetime(2026, 1, 2, tzinfo=UTC))


def test_ai_showcase_entry_archive_transitions_to_archived() -> None:
    entry = AiShowcaseEntryFactory.create_published()
    actor_id = uuid4()
    updated_at = datetime(2026, 1, 2, tzinfo=UTC)

    entry.archive(updated_by=actor_id, updated_at=updated_at)

    assert entry.publication_status == PublicationStatus.ARCHIVED


def test_archived_ai_showcase_entry_can_be_published_again() -> None:
    entry = AiShowcaseEntryFactory.create_published(
        publication_status=PublicationStatus.ARCHIVED
    )
    actor_id = uuid4()
    updated_at = datetime(2026, 1, 3, tzinfo=UTC)

    entry.publish(updated_by=actor_id, updated_at=updated_at)

    assert entry.publication_status == PublicationStatus.PUBLISHED
    assert entry.updated_by == actor_id


def test_ai_showcase_entry_update_rejects_featured_when_not_published() -> None:
    entry = AiShowcaseEntryFactory.create_draft()

    with pytest.raises(InvalidAiShowcaseEntryError, match="Featured"):
        entry.update(
            title=entry.title,
            slug=entry.slug,
            summary=entry.summary,
            content=entry.content,
            is_featured=True,
            updated_by=uuid4(),
            updated_at=datetime(2026, 1, 2, tzinfo=UTC),
            seo_meta=entry.seo_meta,
        )


def test_ai_showcase_entry_allows_featured_when_published() -> None:
    entry = AiShowcaseEntryFactory.create_published()

    entry.update(
        title=entry.title,
        slug=entry.slug,
        summary=entry.summary,
        content=entry.content,
        is_featured=True,
        updated_by=uuid4(),
        updated_at=datetime(2026, 1, 2, tzinfo=UTC),
        seo_meta=entry.seo_meta,
    )

    assert entry.is_featured is True


def test_ai_showcase_entry_rejects_duplicate_technologies() -> None:
    technology_id = uuid4()
    with pytest.raises(DuplicateAiShowcaseTechnologyError):
        AiShowcaseEntryFactory.create(
            technologies=[
                AiShowcaseTechnologyLink(technology_id=technology_id, display_order=0),
                AiShowcaseTechnologyLink(technology_id=technology_id, display_order=1),
            ]
        )


def test_ai_showcase_entry_rejects_self_related_reference() -> None:
    entry_id = uuid7()
    with pytest.raises(SelfRelatedAiShowcaseEntryError):
        AiShowcaseEntryFactory.create(
            id=entry_id,
            related_entries=[
                AiShowcaseRelatedEntryLink(
                    related_entry_id=entry_id,
                    display_order=0,
                )
            ],
        )


def test_ai_showcase_entry_rejects_duplicate_related_entries() -> None:
    related_id = uuid4()
    with pytest.raises(DuplicateRelatedAiShowcaseEntryError):
        AiShowcaseEntryFactory.create(
            related_entries=[
                AiShowcaseRelatedEntryLink(
                    related_entry_id=related_id,
                    display_order=0,
                ),
                AiShowcaseRelatedEntryLink(
                    related_entry_id=related_id,
                    display_order=1,
                ),
            ],
        )


def test_ai_showcase_entry_soft_delete_marks_deleted_at() -> None:
    entry = AiShowcaseEntryFactory.create_draft()
    deleted_at = datetime(2026, 1, 3, tzinfo=UTC)
    actor_id = uuid4()

    entry.soft_delete(at=deleted_at, deleted_by=actor_id)

    assert entry.deleted_at == deleted_at


def test_deleted_ai_showcase_entry_cannot_be_updated() -> None:
    entry = AiShowcaseEntryFactory.create(deleted_at=datetime(2026, 1, 3, tzinfo=UTC))

    with pytest.raises(AiShowcaseEntryAlreadyDeletedError):
        entry.update(
            title=entry.title,
            slug=entry.slug,
            summary=entry.summary,
            content=entry.content,
            is_featured=False,
            updated_by=uuid4(),
            updated_at=datetime(2026, 1, 4, tzinfo=UTC),
            seo_meta=entry.seo_meta,
        )


def test_ai_showcase_entry_rejects_featured_at_construction_when_not_published() -> None:
    with pytest.raises(InvalidAiShowcaseEntryError, match="Featured"):
        AiShowcaseEntryFactory.create(
            publication_status=PublicationStatus.DRAFT,
            is_featured=True,
        )


def test_ai_showcase_entry_publish_rejects_when_deleted() -> None:
    entry = AiShowcaseEntryFactory.create(
        deleted_at=datetime(2026, 1, 3, tzinfo=UTC)
    )

    with pytest.raises(AiShowcaseEntryAlreadyDeletedError):
        entry.publish(updated_by=uuid4(), updated_at=datetime(2026, 1, 4, tzinfo=UTC))


def test_ai_showcase_entry_archive_rejects_when_deleted() -> None:
    entry = AiShowcaseEntryFactory.create_published(
        deleted_at=datetime(2026, 1, 3, tzinfo=UTC)
    )

    with pytest.raises(AiShowcaseEntryAlreadyDeletedError):
        entry.archive(updated_by=uuid4(), updated_at=datetime(2026, 1, 4, tzinfo=UTC))


def test_ai_showcase_entry_soft_delete_rejects_already_deleted() -> None:
    entry = AiShowcaseEntryFactory.create(
        deleted_at=datetime(2026, 1, 3, tzinfo=UTC)
    )

    with pytest.raises(AiShowcaseEntryAlreadyDeletedError):
        entry.soft_delete(
            at=datetime(2026, 1, 4, tzinfo=UTC),
            deleted_by=uuid4(),
        )


def test_ai_showcase_entry_create_accepts_technology_links() -> None:
    technology_id = uuid4()
    entry = AiShowcaseEntryFactory.create(
        technologies=[
            AiShowcaseTechnologyLink(technology_id=technology_id, display_order=0)
        ]
    )

    assert len(entry.technologies) == 1
    assert entry.technologies[0].technology_id == technology_id
