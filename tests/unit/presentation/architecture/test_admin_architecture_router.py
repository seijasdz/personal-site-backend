from datetime import UTC, datetime
from uuid import uuid4

from tests.unit.presentation.architecture.conftest import (
    FakeArchiveArchitectureEntryUseCase,
    FakeCreateArchitectureEntryUseCase,
    FakeDeleteArchitectureEntryUseCase,
    FakeGetArchitectureEntryUseCase,
    FakeListArchitectureEntriesUseCase,
    FakePublishArchitectureEntryUseCase,
)

from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.architecture.application.commands.architecture_entry_commands import (
    CreateArchitectureEntryCommand,
)
from modules.architecture.application.dto.architecture_entry_results import (
    ArchitectureEntryListItemResult,
    ArchitectureEntryListResult,
    ArchitectureEntryResult,
)
from modules.architecture.application.exceptions.architecture_application_errors import (
    ArchitectureEntryNotFoundError,
)
from modules.architecture.application.queries.architecture_entry_queries import (
    GetArchitectureEntryQuery,
    ListArchitectureEntriesQuery,
)
from modules.architecture.domain.exceptions.architecture_errors import (
    DuplicateArchitectureEntrySlugError,
)
from modules.architecture.presentation.dependencies.architecture_dependencies import (
    get_archive_architecture_entry_use_case,
    get_create_architecture_entry_use_case,
    get_delete_architecture_entry_use_case,
    get_get_architecture_entry_use_case,
    get_list_architecture_entries_use_case,
    get_publish_architecture_entry_use_case,
)
from modules.architecture.presentation.dependencies.authorization import (
    require_content_access,
)
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


def test_admin_architecture_routes_are_registered(
    authenticated_architecture_client,
) -> None:
    paths = authenticated_architecture_client.app.openapi()["paths"]

    assert "/api/v1/admin/architecture" in paths
    assert "/api/v1/admin/architecture/{architecture_entry_id}" in paths
    assert "/api/v1/admin/architecture/{architecture_entry_id}/publish" in paths
    assert "/api/v1/admin/architecture/{architecture_entry_id}/archive" in paths


def test_create_architecture_entry_returns_created_response(
    authenticated_architecture_app,
    authenticated_architecture_client,
    current_user,
) -> None:
    architecture_entry_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeCreateArchitectureEntryUseCase()

    async def execute(command: CreateArchitectureEntryCommand) -> ArchitectureEntryResult:
        assert command.title == "System Design"
        assert command.actor_id == current_user.id
        return ArchitectureEntryResult(
            architecture_entry_id=architecture_entry_id,
            title="System Design",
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
    authenticated_architecture_app.dependency_overrides[
        get_create_architecture_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_architecture_client.post(
        "/api/v1/admin/architecture",
        json={
            "title": "System Design",
            "summary": "Summary",
            "content": "Content",
            "slug": "system-design",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json()["architecture_entry_id"] == str(architecture_entry_id)


def test_get_architecture_entry_returns_not_found(
    authenticated_architecture_app,
    authenticated_architecture_client,
) -> None:
    fake_use_case = FakeGetArchitectureEntryUseCase()

    async def execute(query: GetArchitectureEntryQuery) -> ArchitectureEntryResult:
        raise ArchitectureEntryNotFoundError(
            f"Architecture entry not found: {query.architecture_entry_id!r}."
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_architecture_app.dependency_overrides[
        get_get_architecture_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_architecture_client.get(
        f"/api/v1/admin/architecture/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_publish_architecture_entry_returns_ok(
    authenticated_architecture_app,
    authenticated_architecture_client,
    current_user,
) -> None:
    architecture_entry_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakePublishArchitectureEntryUseCase()

    async def execute(command) -> ArchitectureEntryResult:
        return ArchitectureEntryResult(
            architecture_entry_id=architecture_entry_id,
            title="System Design",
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
    authenticated_architecture_app.dependency_overrides[
        get_publish_architecture_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_architecture_client.post(
        f"/api/v1/admin/architecture/{architecture_entry_id}/publish",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["publication_status"] == "published"


def test_archive_architecture_entry_returns_ok(
    authenticated_architecture_app,
    authenticated_architecture_client,
    current_user,
) -> None:
    architecture_entry_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeArchiveArchitectureEntryUseCase()

    async def execute(command) -> ArchitectureEntryResult:
        return ArchitectureEntryResult(
            architecture_entry_id=architecture_entry_id,
            title="System Design",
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
    authenticated_architecture_app.dependency_overrides[
        get_archive_architecture_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_architecture_client.post(
        f"/api/v1/admin/architecture/{architecture_entry_id}/archive",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["publication_status"] == "archived"


def test_delete_architecture_entry_returns_no_content(
    authenticated_architecture_app,
    authenticated_architecture_client,
) -> None:
    fake_use_case = FakeDeleteArchitectureEntryUseCase()

    async def execute(command) -> None:
        return None

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_architecture_app.dependency_overrides[
        get_delete_architecture_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_architecture_client.delete(
        f"/api/v1/admin/architecture/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 204


def test_list_architecture_entries_returns_paginated_response(
    authenticated_architecture_app,
    authenticated_architecture_client,
) -> None:
    fake_use_case = FakeListArchitectureEntriesUseCase()

    async def execute(query: ListArchitectureEntriesQuery) -> ArchitectureEntryListResult:
        assert query.page == 1
        return ArchitectureEntryListResult(
            items=[
                ArchitectureEntryListItemResult(
                    architecture_entry_id=uuid7(),
                    title="System Design",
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
    authenticated_architecture_app.dependency_overrides[
        get_list_architecture_entries_use_case
    ] = lambda: fake_use_case

    response = authenticated_architecture_client.get(
        "/api/v1/admin/architecture",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_create_architecture_entry_returns_duplicate_slug_conflict(
    authenticated_architecture_app,
    authenticated_architecture_client,
) -> None:
    fake_use_case = FakeCreateArchitectureEntryUseCase()

    async def execute(command: CreateArchitectureEntryCommand) -> ArchitectureEntryResult:
        raise DuplicateArchitectureEntrySlugError("duplicate slug")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_architecture_app.dependency_overrides[
        get_create_architecture_entry_use_case
    ] = lambda: fake_use_case

    response = authenticated_architecture_client.post(
        "/api/v1/admin/architecture",
        json={
            "title": "System Design",
            "summary": "Summary",
            "content": "Content",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_architecture_routes_require_authentication(architecture_client) -> None:
    response = architecture_client.get("/api/v1/admin/architecture")
    assert response.status_code == 401


def test_architecture_routes_reject_unauthorized_role(
    authenticated_architecture_app,
    authenticated_architecture_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError("denied")

    authenticated_architecture_app.dependency_overrides[require_content_access] = (
        deny_access
    )

    response = authenticated_architecture_client.get(
        "/api/v1/admin/architecture",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_create_architecture_entry_returns_422_for_invalid_cover_media_id(
    authenticated_architecture_client,
) -> None:
    response = authenticated_architecture_client.post(
        "/api/v1/admin/architecture",
        json={
            "title": "System Design",
            "summary": "Summary",
            "content": "Content",
            "cover_media_id": "not-a-uuid",
        },
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_create_architecture_entry_returns_422_for_missing_required_fields(
    authenticated_architecture_client,
) -> None:
    response = authenticated_architecture_client.post(
        "/api/v1/admin/architecture",
        json={"title": "System Design"},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422
