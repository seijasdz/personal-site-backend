from datetime import UTC, datetime
from uuid import uuid4

from tests.unit.presentation.ai.conftest import (
    FakeArchiveAiShowcaseEntryUseCase,
    FakeCreateAiShowcaseEntryUseCase,
    FakeDeleteAiShowcaseEntryUseCase,
    FakeGetAiShowcaseEntryUseCase,
    FakeListAiShowcaseEntriesUseCase,
    FakePublishAiShowcaseEntryUseCase,
)

from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.ai.application.commands.ai_showcase_entry_commands import (
    CreateAiShowcaseEntryCommand,
)
from modules.ai.application.dto.ai_showcase_entry_results import (
    AiShowcaseEntryListItemResult,
    AiShowcaseEntryListResult,
    AiShowcaseEntryResult,
)
from modules.ai.application.exceptions.ai_showcase_application_errors import (
    AiShowcaseEntryNotFoundError,
)
from modules.ai.application.queries.ai_showcase_entry_queries import (
    GetAiShowcaseEntryQuery,
    ListAiShowcaseEntriesQuery,
)
from modules.ai.domain.exceptions.ai_showcase_errors import (
    DuplicateAiShowcaseEntrySlugError,
)
from modules.ai.presentation.dependencies.ai_showcase_dependencies import (
    get_archive_ai_showcase_entry_use_case,
    get_create_ai_showcase_entry_use_case,
    get_delete_ai_showcase_entry_use_case,
    get_get_ai_showcase_entry_use_case,
    get_list_ai_showcase_entries_use_case,
    get_publish_ai_showcase_entry_use_case,
)
from modules.ai.presentation.dependencies.authorization import (
    require_content_access,
)
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


def test_admin_ai_showcase_routes_are_registered(
    authenticated_ai_showcase_client,
) -> None:
    paths = authenticated_ai_showcase_client.app.openapi()["paths"]

    assert "/api/v1/admin/ai-showcase" in paths
    assert "/api/v1/admin/ai-showcase/{ai_showcase_entry_id}" in paths
    assert "/api/v1/admin/ai-showcase/{ai_showcase_entry_id}/publish" in paths
    assert "/api/v1/admin/ai-showcase/{ai_showcase_entry_id}/archive" in paths


def test_create_ai_showcase_entry_returns_created_response(
    authenticated_ai_showcase_app,
    authenticated_ai_showcase_client,
    current_user,
) -> None:
    ai_showcase_entry_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateAiShowcaseEntryUseCase()

    async def execute(command: CreateAiShowcaseEntryCommand) -> AiShowcaseEntryResult:
        assert command.title == "AI Demo"
        assert command.actor_id == current_user.id
        return AiShowcaseEntryResult(
            ai_showcase_entry_id=ai_showcase_entry_id,
            title="AI Demo",
            slug="system-design",
            summary="Summary",
            content="Content",
            publication_status=PublicationStatus.DRAFT,
            is_featured=False,
            publish_at=None,
            seo_meta=SeoMeta(),
            cover_media_id=None,
            technologies=[],
            related_entries=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_ai_showcase_app.dependency_overrides[
        get_create_ai_showcase_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_ai_showcase_client.post(
        "/api/v1/admin/ai-showcase",
        json={
            "title": "AI Demo",
            "summary": "Summary",
            "content": "Content",
            "slug": "system-design",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json()["ai_showcase_entry_id"] == str(ai_showcase_entry_id)


def test_get_ai_showcase_entry_returns_not_found(
    authenticated_ai_showcase_app,
    authenticated_ai_showcase_client,
) -> None:
    fake_use_case = FakeGetAiShowcaseEntryUseCase()

    async def execute(query: GetAiShowcaseEntryQuery) -> AiShowcaseEntryResult:
        raise AiShowcaseEntryNotFoundError(
            f"AI showcase entry not found: {query.ai_showcase_entry_id!r}."
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_ai_showcase_app.dependency_overrides[
        get_get_ai_showcase_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_ai_showcase_client.get(
        f"/api/v1/admin/ai-showcase/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_publish_ai_showcase_entry_returns_ok(
    authenticated_ai_showcase_app,
    authenticated_ai_showcase_client,
    current_user,
) -> None:
    ai_showcase_entry_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakePublishAiShowcaseEntryUseCase()

    async def execute(command) -> AiShowcaseEntryResult:
        return AiShowcaseEntryResult(
            ai_showcase_entry_id=ai_showcase_entry_id,
            title="AI Demo",
            slug="system-design",
            summary="Summary",
            content="Content",
            publication_status=PublicationStatus.PUBLISHED,
            is_featured=False,
            publish_at=None,
            seo_meta=SeoMeta(),
            cover_media_id=None,
            technologies=[],
            related_entries=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_ai_showcase_app.dependency_overrides[
        get_publish_ai_showcase_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_ai_showcase_client.post(
        f"/api/v1/admin/ai-showcase/{ai_showcase_entry_id}/publish",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["publication_status"] == "published"


def test_archive_ai_showcase_entry_returns_ok(
    authenticated_ai_showcase_app,
    authenticated_ai_showcase_client,
    current_user,
) -> None:
    ai_showcase_entry_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeArchiveAiShowcaseEntryUseCase()

    async def execute(command) -> AiShowcaseEntryResult:
        return AiShowcaseEntryResult(
            ai_showcase_entry_id=ai_showcase_entry_id,
            title="AI Demo",
            slug="system-design",
            summary="Summary",
            content="Content",
            publication_status=PublicationStatus.ARCHIVED,
            is_featured=False,
            publish_at=None,
            seo_meta=SeoMeta(),
            cover_media_id=None,
            technologies=[],
            related_entries=[],
            created_by=current_user.id,
            updated_by=current_user.id,
            created_at=created_at,
            updated_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_ai_showcase_app.dependency_overrides[
        get_archive_ai_showcase_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_ai_showcase_client.post(
        f"/api/v1/admin/ai-showcase/{ai_showcase_entry_id}/archive",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["publication_status"] == "archived"


def test_delete_ai_showcase_entry_returns_no_content(
    authenticated_ai_showcase_app,
    authenticated_ai_showcase_client,
) -> None:
    fake_use_case = FakeDeleteAiShowcaseEntryUseCase()

    async def execute(command) -> None:
        return None

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_ai_showcase_app.dependency_overrides[
        get_delete_ai_showcase_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_ai_showcase_client.delete(
        f"/api/v1/admin/ai-showcase/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 204


def test_list_ai_showcase_entries_returns_paginated_response(
    authenticated_ai_showcase_app,
    authenticated_ai_showcase_client,
) -> None:
    fake_use_case = FakeListAiShowcaseEntriesUseCase()

    async def execute(query: ListAiShowcaseEntriesQuery) -> AiShowcaseEntryListResult:
        assert query.page == 1
        return AiShowcaseEntryListResult(
            items=[
                AiShowcaseEntryListItemResult(
                    ai_showcase_entry_id=uuid7(),
                    title="AI Demo",
                    slug="system-design",
                    summary="Summary",
                    publication_status=PublicationStatus.DRAFT,
                    is_featured=False,
                    created_at=datetime(2026, 1, 1, tzinfo=UTC),
                    updated_at=datetime(2026, 1, 1, tzinfo=UTC),
                )
            ],
            page=1,
            page_size=20,
            total=1,
            pages=1,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_ai_showcase_app.dependency_overrides[
        get_list_ai_showcase_entries_use_case
    ] = lambda: fake_use_case

    response = authenticated_ai_showcase_client.get(
        "/api/v1/admin/ai-showcase",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_create_ai_showcase_entry_returns_duplicate_slug_conflict(
    authenticated_ai_showcase_app,
    authenticated_ai_showcase_client,
) -> None:
    fake_use_case = FakeCreateAiShowcaseEntryUseCase()

    async def execute(command: CreateAiShowcaseEntryCommand) -> AiShowcaseEntryResult:
        raise DuplicateAiShowcaseEntrySlugError("duplicate slug")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_ai_showcase_app.dependency_overrides[
        get_create_ai_showcase_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_ai_showcase_client.post(
        "/api/v1/admin/ai-showcase",
        json={
            "title": "AI Demo",
            "summary": "Summary",
            "content": "Content",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_ai_showcase_routes_require_authentication(ai_showcase_client) -> None:
    response = ai_showcase_client.get("/api/v1/admin/ai-showcase")
    assert response.status_code == 401


def test_ai_showcase_routes_reject_unauthorized_role(
    authenticated_ai_showcase_app,
    authenticated_ai_showcase_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError("denied")

    authenticated_ai_showcase_app.dependency_overrides[require_content_access] = (
        deny_access
    )

    response = authenticated_ai_showcase_client.get(
        "/api/v1/admin/ai-showcase",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_create_ai_showcase_entry_returns_422_for_invalid_cover_media_id(
    authenticated_ai_showcase_client,
) -> None:
    response = authenticated_ai_showcase_client.post(
        "/api/v1/admin/ai-showcase",
        json={
            "title": "AI Demo",
            "summary": "Summary",
            "content": "Content",
            "cover_media_id": "not-a-uuid",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_create_ai_showcase_entry_returns_422_for_missing_required_fields(
    authenticated_ai_showcase_client,
) -> None:
    response = authenticated_ai_showcase_client.post(
        "/api/v1/admin/ai-showcase",
        json={"title": "AI Demo"},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422
