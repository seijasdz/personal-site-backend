from datetime import UTC, date, datetime
from uuid import uuid4

from tests.unit.certifications.conftest import CertificationFactory

from modules.certifications.domain.value_objects.certification_technology_link import (
    CertificationTechnologyLink,
)
from modules.certifications.infrastructure.database.certification_model import (
    CertificationModel,
)
from modules.certifications.infrastructure.mappers.certification_mapper import (
    CertificationMapper,
)


def test_certification_mapper_to_domain_maps_all_fields() -> None:
    actor_id = uuid4()
    technology_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    certification = CertificationFactory.create(
        title="AWS Solutions Architect",
        slug="aws-solutions-architect",
        created_by=actor_id,
        created_at=created_at,
        technologies=[
            CertificationTechnologyLink(technology_id=technology_id, display_order=0)
        ],
    )
    model = CertificationMapper.to_model(certification)
    technology_models = CertificationMapper.to_technology_models(certification)

    domain = CertificationMapper.to_domain(
        model,
        technology_models=technology_models,
    )

    assert domain.slug == "aws-solutions-architect"
    assert domain.technologies[0].technology_id == technology_id


def test_certification_mapper_update_model_applies_entity_state() -> None:
    actor_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    updated_at = datetime(2026, 2, 1, tzinfo=UTC)
    certification = CertificationFactory.create(
        title="AWS",
        slug="aws",
        created_by=actor_id,
        created_at=created_at,
    )
    model = CertificationModel(
        id=certification.id,
        title="Old Title",
        slug="old-slug",
        issuer="Old Issuer",
        issued_at=date(2020, 1, 1),
        expires_at=None,
        credential_id=None,
        credential_url=None,
        is_featured=False,
        badge_media_id=None,
        created_by=actor_id,
        updated_by=actor_id,
        created_at=created_at,
        updated_at=created_at,
    )
    certification.update(
        title="AWS Solutions Architect",
        slug="aws-solutions-architect",
        issuer="Amazon Web Services",
        issued_at=date(2024, 6, 1),
        is_featured=True,
        updated_by=actor_id,
        updated_at=updated_at,
    )

    CertificationMapper.update_model(model, certification)

    assert model.title == "AWS Solutions Architect"
    assert model.is_featured is True
    assert model.updated_at == updated_at
