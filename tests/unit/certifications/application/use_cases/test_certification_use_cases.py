from datetime import UTC, date, datetime
from uuid import uuid4

import pytest
from tests.unit.certifications.application.fakes import (
    FakeCertificationRepository,
    FakeMediaAssetExistencePort,
    FakeTechnologyExistencePort,
    FakeUnitOfWork,
    fake_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.certifications.conftest import CertificationFactory

from core.uuid7 import uuid7
from modules.certifications.application.commands.certification_commands import (
    CertificationTechnologyCommand,
    CreateCertificationCommand,
    DeleteCertificationCommand,
    UpdateCertificationCommand,
)
from modules.certifications.application.exceptions.certification_application_errors import (  # noqa: E501
    CertificationNotFoundError,
    MediaReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.certifications.application.queries.certification_queries import (
    GetCertificationQuery,
    ListCertificationsQuery,
)
from modules.certifications.application.use_cases.certification_query_use_cases import (
    GetCertificationUseCase,
    ListCertificationsUseCase,
)
from modules.certifications.application.use_cases.create_certification_use_case import (
    CreateCertificationUseCase,
)
from modules.certifications.application.use_cases.delete_certification_use_case import (
    DeleteCertificationUseCase,
)
from modules.certifications.application.use_cases.update_certification_use_case import (
    UpdateCertificationUseCase,
)
from modules.certifications.domain.exceptions.certification_errors import (
    DuplicateCertificationSlugError,
    DuplicateCertificationTechnologyError,
)


class FixedClock:
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(datetime(2026, 1, 1, tzinfo=UTC))


@pytest.mark.asyncio
async def test_create_certification_success(fixed_clock: FixedClock) -> None:
    actor_id = uuid4()
    technology_id = uuid4()
    use_case = CreateCertificationUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeCertificationRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort({technology_id}),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        CreateCertificationCommand(
            title="AWS Solutions Architect",
            issuer="Amazon Web Services",
            issued_at=date(2024, 6, 1),
            is_featured=True,
            actor_id=actor_id,
            slug="aws-solutions-architect",
            technologies=[
                CertificationTechnologyCommand(
                    technology_id=technology_id,
                    display_order=0,
                )
            ],
        )
    )

    assert result.slug == "aws-solutions-architect"
    assert len(result.technologies) == 1


@pytest.mark.asyncio
async def test_create_certification_rejects_missing_media(
    fixed_clock: FixedClock,
) -> None:
    use_case = CreateCertificationUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeCertificationRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(MediaReferenceNotFoundError):
        await use_case.execute(
            CreateCertificationCommand(
                title="AWS",
                issuer="AWS",
                issued_at=date(2024, 1, 1),
                is_featured=False,
                actor_id=uuid4(),
                badge_media_id=uuid4(),
            )
        )


@pytest.mark.asyncio
async def test_create_certification_rejects_missing_technology(
    fixed_clock: FixedClock,
) -> None:
    use_case = CreateCertificationUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeCertificationRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(TechnologyReferenceNotFoundError):
        await use_case.execute(
            CreateCertificationCommand(
                title="AWS",
                issuer="AWS",
                issued_at=date(2024, 1, 1),
                is_featured=False,
                actor_id=uuid4(),
                technologies=[
                    CertificationTechnologyCommand(
                        technology_id=uuid4(),
                        display_order=0,
                    )
                ],
            )
        )


@pytest.mark.asyncio
async def test_create_certification_maps_duplicate_slug(
    fixed_clock: FixedClock,
) -> None:
    existing = CertificationFactory.create(slug="aws")
    repository = FakeCertificationRepository(certifications={existing.id: existing})
    use_case = CreateCertificationUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(DuplicateCertificationSlugError):
        await use_case.execute(
            CreateCertificationCommand(
                title="Other",
                issuer="AWS",
                issued_at=date(2024, 1, 1),
                is_featured=False,
                actor_id=uuid4(),
                slug="aws",
            )
        )


@pytest.mark.asyncio
async def test_create_certification_rejects_duplicate_technologies(
    fixed_clock: FixedClock,
) -> None:
    technology_id = uuid4()
    use_case = CreateCertificationUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeCertificationRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort({technology_id}),
        clock=fixed_clock,
    )

    with pytest.raises(DuplicateCertificationTechnologyError):
        await use_case.execute(
            CreateCertificationCommand(
                title="AWS",
                issuer="AWS",
                issued_at=date(2024, 1, 1),
                is_featured=False,
                actor_id=uuid4(),
                technologies=[
                    CertificationTechnologyCommand(
                        technology_id=technology_id,
                        display_order=0,
                    ),
                    CertificationTechnologyCommand(
                        technology_id=technology_id,
                        display_order=1,
                    ),
                ],
            )
        )


@pytest.mark.asyncio
async def test_get_certification_raises_not_found() -> None:
    use_case = GetCertificationUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeCertificationRepository()),
    )

    with pytest.raises(CertificationNotFoundError):
        await use_case.execute(GetCertificationQuery(certification_id=uuid7()))


@pytest.mark.asyncio
async def test_update_certification_success(fixed_clock: FixedClock) -> None:
    certification = CertificationFactory.create()
    repository = FakeCertificationRepository(
        certifications={certification.id: certification}
    )
    use_case = UpdateCertificationUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        UpdateCertificationCommand(
            certification_id=certification.id,
            title="Azure Fundamentals",
            issuer="Microsoft",
            issued_at=date(2023, 1, 1),
            is_featured=True,
            actor_id=certification.created_by,
            slug="azure-fundamentals",
        )
    )

    assert result.title == "Azure Fundamentals"


@pytest.mark.asyncio
async def test_delete_certification_hard_deletes() -> None:
    certification = CertificationFactory.create()
    repository = FakeCertificationRepository(
        certifications={certification.id: certification}
    )
    use_case = DeleteCertificationUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    await use_case.execute(
        DeleteCertificationCommand(
            certification_id=certification.id,
            actor_id=certification.created_by,
        )
    )

    assert repository.deleted_ids == [certification.id]


@pytest.mark.asyncio
async def test_list_certifications_returns_paginated_items() -> None:
    first = CertificationFactory.create(
        slug="first",
        title="First",
        issued_at=date(2024, 1, 1),
    )
    second = CertificationFactory.create(
        slug="second",
        title="Second",
        issued_at=date(2023, 1, 1),
    )
    repository = FakeCertificationRepository(
        certifications={first.id: first, second.id: second}
    )
    use_case = ListCertificationsUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    result = await use_case.execute(ListCertificationsQuery(page=1, page_size=20))

    assert result.total == 2
    assert result.items[0].slug == "first"
