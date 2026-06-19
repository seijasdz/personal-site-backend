from datetime import UTC, date, datetime
from uuid import uuid4

import pytest

from core.database.pagination import PaginatedResult
from modules.experience.application.queries.public_experience_queries import (
    ListPublicExperiencesQuery,
)
from modules.experience.application.use_cases.public_experience_use_cases import (
    ListPublicExperiencesUseCase,
)
from modules.experience.domain.read_models.public_experience_read_models import (
    PublicExperienceListItemReadModel,
    PublicExperienceTechnologyReadModel,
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


class FakePublicExperienceReadRepository:
    def __init__(self, *, items: list[PublicExperienceListItemReadModel]) -> None:
        self._items = items

    async def list_entries(self, page_request) -> PaginatedResult:
        return PaginatedResult(
            items=self._items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=len(self._items),
        )


@pytest.mark.asyncio
async def test_list_public_experiences_returns_paginated_results() -> None:
    experience_id = uuid4()
    technology_id = uuid4()
    repository = FakePublicExperienceReadRepository(
        items=[
            PublicExperienceListItemReadModel(
                id=experience_id,
                company="Acme Corp",
                company_url="https://acme.example.com",
                position="Senior Engineer",
                description="Built platform services.",
                start_date=date(2024, 1, 1),
                end_date=None,
                is_current=True,
                display_order=0,
                logo_media_id=None,
                technologies=[
                    PublicExperienceTechnologyReadModel(
                        technology_id=technology_id,
                        display_order=0,
                    )
                ],
                created_at=datetime(2026, 1, 1, tzinfo=UTC),
                updated_at=datetime(2026, 1, 1, tzinfo=UTC),
            )
        ]
    )
    use_case = ListPublicExperiencesUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
    )

    result = await use_case.execute(
        ListPublicExperiencesQuery(page=1, page_size=20)
    )

    assert result.total == 1
    assert result.items[0].company == "Acme Corp"
    assert result.items[0].technologies[0].technology_id == technology_id
