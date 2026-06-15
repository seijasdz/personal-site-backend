from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from modules.architecture.application.queries.architecture_entry_queries import (
    GetArchitectureEntryQuery,
    ListArchitectureEntriesQuery,
)
from modules.architecture.application.use_cases.architecture_entry_query_use_cases import (  # noqa: E501
    GetArchitectureEntryUseCase,
    ListArchitectureEntriesUseCase,
)
from modules.architecture.application.use_cases.archive_architecture_entry_use_case import (  # noqa: E501
    ArchiveArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.create_architecture_entry_use_case import (  # noqa: E501
    CreateArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.delete_architecture_entry_use_case import (  # noqa: E501
    DeleteArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.publish_architecture_entry_use_case import (  # noqa: E501
    PublishArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.update_architecture_entry_use_case import (  # noqa: E501
    UpdateArchitectureEntryUseCase,
)
from modules.architecture.presentation.dependencies.architecture_dependencies import (
    get_archive_architecture_entry_use_case,
    get_create_architecture_entry_use_case,
    get_delete_architecture_entry_use_case,
    get_get_architecture_entry_use_case,
    get_list_architecture_entries_use_case,
    get_publish_architecture_entry_use_case,
    get_update_architecture_entry_use_case,
)
from modules.architecture.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.architecture.presentation.mappers.architecture_presentation_mapper import (
    ArchitecturePresentationMapper,
)
from modules.architecture.presentation.requests.architecture_entry_requests import (
    CreateArchitectureEntryRequest,
    UpdateArchitectureEntryRequest,
)
from modules.architecture.presentation.responses.architecture_entry_responses import (
    ArchitectureEntryListResponse,
    ArchitectureEntryResponse,
)
from modules.auth.presentation.models.current_user import CurrentUser

router = APIRouter(prefix="/admin/architecture", tags=["admin-architecture"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=ArchitectureEntryResponse,
)
async def create_architecture_entry(
    request: CreateArchitectureEntryRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        CreateArchitectureEntryUseCase,
        Depends(get_create_architecture_entry_use_case),
    ],
) -> ArchitectureEntryResponse:
    result = await use_case.execute(
        ArchitecturePresentationMapper.to_create_entry_command(
            request,
            actor_id=current_user.id,
        )
    )
    return ArchitecturePresentationMapper.to_entry_response(result)


@router.get("", response_model=ArchitectureEntryListResponse)
async def list_architecture_entries(
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        ListArchitectureEntriesUseCase,
        Depends(get_list_architecture_entries_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ArchitectureEntryListResponse:
    _ = current_user
    result = await use_case.execute(
        ListArchitectureEntriesQuery(page=page, page_size=page_size)
    )
    return ArchitecturePresentationMapper.to_entry_list_response(result)


@router.get("/{architecture_entry_id}", response_model=ArchitectureEntryResponse)
async def get_architecture_entry(
    architecture_entry_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        GetArchitectureEntryUseCase,
        Depends(get_get_architecture_entry_use_case),
    ],
) -> ArchitectureEntryResponse:
    _ = current_user
    result = await use_case.execute(
        GetArchitectureEntryQuery(architecture_entry_id=architecture_entry_id)
    )
    return ArchitecturePresentationMapper.to_entry_response(result)


@router.patch("/{architecture_entry_id}", response_model=ArchitectureEntryResponse)
async def update_architecture_entry(
    architecture_entry_id: UUID,
    request: UpdateArchitectureEntryRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        UpdateArchitectureEntryUseCase,
        Depends(get_update_architecture_entry_use_case),
    ],
) -> ArchitectureEntryResponse:
    result = await use_case.execute(
        ArchitecturePresentationMapper.to_update_entry_command(
            architecture_entry_id,
            request,
            actor_id=current_user.id,
        )
    )
    return ArchitecturePresentationMapper.to_entry_response(result)


@router.delete("/{architecture_entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_architecture_entry(
    architecture_entry_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        DeleteArchitectureEntryUseCase,
        Depends(get_delete_architecture_entry_use_case),
    ],
) -> None:
    await use_case.execute(
        ArchitecturePresentationMapper.to_delete_entry_command(
            architecture_entry_id,
            actor_id=current_user.id,
        )
    )


@router.post(
    "/{architecture_entry_id}/publish",
    response_model=ArchitectureEntryResponse,
)
async def publish_architecture_entry(
    architecture_entry_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        PublishArchitectureEntryUseCase,
        Depends(get_publish_architecture_entry_use_case),
    ],
) -> ArchitectureEntryResponse:
    result = await use_case.execute(
        ArchitecturePresentationMapper.to_publish_entry_command(
            architecture_entry_id,
            actor_id=current_user.id,
        )
    )
    return ArchitecturePresentationMapper.to_entry_response(result)


@router.post(
    "/{architecture_entry_id}/archive",
    response_model=ArchitectureEntryResponse,
)
async def archive_architecture_entry(
    architecture_entry_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        ArchiveArchitectureEntryUseCase,
        Depends(get_archive_architecture_entry_use_case),
    ],
) -> ArchitectureEntryResponse:
    result = await use_case.execute(
        ArchitecturePresentationMapper.to_archive_entry_command(
            architecture_entry_id,
            actor_id=current_user.id,
        )
    )
    return ArchitecturePresentationMapper.to_entry_response(result)
