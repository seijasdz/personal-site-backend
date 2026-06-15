from datetime import UTC, date, datetime
from uuid import uuid4

import pytest

from core.uuid7 import uuid7
from modules.certifications.domain.entities.certification import Certification
from modules.certifications.domain.exceptions.certification_errors import (
    DuplicateCertificationTechnologyError,
    InvalidCertificationError,
)
from modules.certifications.domain.value_objects.certification_technology_link import (
    CertificationTechnologyLink,
)


def test_certification_create_sets_audit_fields() -> None:
    actor_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    certification = Certification.create(
        id=uuid7(),
        title="AWS Solutions Architect",
        slug="aws-solutions-architect",
        issuer="Amazon Web Services",
        issued_at=date(2024, 6, 1),
        is_featured=True,
        created_by=actor_id,
        created_at=created_at,
    )

    assert certification.created_by == actor_id
    assert certification.updated_by == actor_id


def test_certification_rejects_empty_title() -> None:
    with pytest.raises(InvalidCertificationError, match="title"):
        Certification.create(
            id=uuid7(),
            title="   ",
            slug="aws",
            issuer="AWS",
            issued_at=date(2024, 1, 1),
            is_featured=False,
            created_by=uuid4(),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )


def test_certification_rejects_duplicate_technologies() -> None:
    technology_id = uuid4()
    with pytest.raises(DuplicateCertificationTechnologyError):
        Certification.create(
            id=uuid7(),
            title="AWS",
            slug="aws",
            issuer="AWS",
            issued_at=date(2024, 1, 1),
            is_featured=False,
            created_by=uuid4(),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
            technologies=[
                CertificationTechnologyLink(
                    technology_id=technology_id,
                    display_order=0,
                ),
                CertificationTechnologyLink(
                    technology_id=technology_id,
                    display_order=1,
                ),
            ],
        )


def test_certification_update_changes_mutable_fields() -> None:
    certification = Certification.create(
        id=uuid7(),
        title="AWS",
        slug="aws",
        issuer="AWS",
        issued_at=date(2024, 1, 1),
        is_featured=False,
        created_by=uuid4(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    actor_id = certification.created_by
    updated_at = datetime(2026, 2, 1, tzinfo=UTC)

    certification.update(
        title="Azure Fundamentals",
        slug="azure-fundamentals",
        issuer="Microsoft",
        issued_at=date(2023, 1, 1),
        expires_at=date(2026, 1, 1),
        is_featured=True,
        updated_by=actor_id,
        updated_at=updated_at,
    )

    assert certification.title == "Azure Fundamentals"
    assert certification.is_featured is True


def test_certification_generates_slug_from_title_when_not_provided() -> None:
    from modules.certifications.application.slug_resolution import (
        resolve_certification_slug,
    )

    slug = resolve_certification_slug(title="AWS Solutions Architect", slug=None)

    assert slug.value == "aws-solutions-architect"
