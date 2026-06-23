from datetime import UTC, date, datetime
from uuid import uuid4

import pytest

from core.database.pagination import PaginatedResult
from modules.certifications.application.queries.public_certification_queries import (
    ListPublicCertificationsQuery,
)
from modules.certifications.application.use_cases.public_certification_use_cases import (
    ListPublicCertificationsUseCase,
)
from modules.certifications.domain.read_models.public_certification_read_models import (
    PublicCertificationListFilters,
    PublicCertificationListItemReadModel,
    PublicCertificationTechnologyReadModel,
)


class FakeUnitOfWork:
    def __init__(self, session: object) -> None:
        self.session = session

    async def __aenter__(self) -> "FakeUnitOfWork":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        return None

    async def commit(self) -> None:
        return None


class FakePublicCertificationReadRepository:
    def __init__(self, *, items: list[PublicCertificationListItemReadModel]) -> None:
        self._items = items
        self.last_filters: PublicCertificationListFilters | None = None

    async def list_certifications(
        self,
        page_request,
        filters: PublicCertificationListFilters,
    ) -> PaginatedResult:
        self.last_filters = filters
        return PaginatedResult(
            items=self._items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=len(self._items),
        )


@pytest.mark.asyncio
async def test_list_public_certifications_returns_paginated_results() -> None:
    certification_id = uuid4()
    technology_id = uuid4()
    repository = FakePublicCertificationReadRepository(
        items=[
            PublicCertificationListItemReadModel(
                id=certification_id,
                title="AWS Solutions Architect",
                slug="aws-solutions-architect",
                issuer="Amazon Web Services",
                issued_at=date(2024, 6, 1),
                expires_at=date(2027, 6, 1),
                credential_id="ABC123",
                credential_url="https://aws.amazon.com/verification",
                is_featured=True,
                badge_media_id=None,
                badge_key="aws-solutions-architect",
                badge_image_url="https://cdn.example.com/badges/aws.png",
                technologies=[
                    PublicCertificationTechnologyReadModel(
                        technology_id=technology_id,
                        display_order=0,
                    )
                ],
                created_at=datetime(2026, 1, 1, tzinfo=UTC),
                updated_at=datetime(2026, 1, 1, tzinfo=UTC),
            )
        ]
    )
    use_case = ListPublicCertificationsUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
    )

    result = await use_case.execute(
        ListPublicCertificationsQuery(page=1, page_size=20, featured=True)
    )

    assert repository.last_filters == PublicCertificationListFilters(featured=True)
    assert result.total == 1
    assert result.items[0].title == "AWS Solutions Architect"
    assert result.items[0].technologies[0].technology_id == technology_id
