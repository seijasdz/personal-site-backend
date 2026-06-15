from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from modules.ai.application.queries.ai_showcase_entry_queries import (
    GetAiShowcaseEntryQuery,
    ListAiShowcaseEntriesQuery,
)
from modules.ai.application.use_cases.ai_showcase_entry_query_use_cases import (  # noqa: E501
    GetAiShowcaseEntryUseCase,
    ListAiShowcaseEntriesUseCase,
)
from modules.ai.application.use_cases.archive_ai_showcase_entry_use_case import (  # noqa: E501
    ArchiveAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.create_ai_showcase_entry_use_case import (  # noqa: E501
    CreateAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.delete_ai_showcase_entry_use_case import (  # noqa: E501
    DeleteAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.publish_ai_showcase_entry_use_case import (  # noqa: E501
    PublishAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.update_ai_showcase_entry_use_case import (  # noqa: E501
    UpdateAiShowcaseEntryUseCase,
)
from modules.ai.presentation.dependencies.ai_showcase_dependencies import (
    get_archive_ai_showcase_entry_use_case,
    get_create_ai_showcase_entry_use_case,
    get_delete_ai_showcase_entry_use_case,
    get_get_ai_showcase_entry_use_case,
    get_list_ai_showcase_entries_use_case,
    get_publish_ai_showcase_entry_use_case,
    get_update_ai_showcase_entry_use_case,
)
from modules.ai.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.ai.presentation.mappers.ai_showcase_presentation_mapper import (
    AiShowcasePresentationMapper,
)
from modules.ai.presentation.requests.ai_showcase_entry_requests import (
    CreateAiShowcaseEntryRequest,
    UpdateAiShowcaseEntryRequest,
)
from modules.ai.presentation.responses.ai_showcase_entry_responses import (
    AiShowcaseEntryListResponse,
    AiShowcaseEntryResponse,
)
from modules.auth.presentation.models.current_user import CurrentUser

router = APIRouter(prefix="/admin/ai-showcase", tags=["admin-ai-showcase"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=AiShowcaseEntryResponse,
)
async def create_ai_showcase_entry(
    request: CreateAiShowcaseEntryRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        CreateAiShowcaseEntryUseCase,
        Depends(get_create_ai_showcase_entry_use_case),
    ],
) -> AiShowcaseEntryResponse:
    result = await use_case.execute(
        AiShowcasePresentationMapper.to_create_entry_command(
            request,
            actor_id=current_user.id,
        )
    )
    return AiShowcasePresentationMapper.to_entry_response(result)


@router.get("", response_model=AiShowcaseEntryListResponse)
async def list_ai_showcase_entries(
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        ListAiShowcaseEntriesUseCase,
        Depends(get_list_ai_showcase_entries_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> AiShowcaseEntryListResponse:
    _ = current_user
    result = await use_case.execute(
        ListAiShowcaseEntriesQuery(page=page, page_size=page_size)
    )
    return AiShowcasePresentationMapper.to_entry_list_response(result)


@router.get("/{ai_showcase_entry_id}", response_model=AiShowcaseEntryResponse)
async def get_ai_showcase_entry(
    ai_showcase_entry_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        GetAiShowcaseEntryUseCase,
        Depends(get_get_ai_showcase_entry_use_case),
    ],
) -> AiShowcaseEntryResponse:
    _ = current_user
    result = await use_case.execute(
        GetAiShowcaseEntryQuery(ai_showcase_entry_id=ai_showcase_entry_id)
    )
    return AiShowcasePresentationMapper.to_entry_response(result)


@router.patch("/{ai_showcase_entry_id}", response_model=AiShowcaseEntryResponse)
async def update_ai_showcase_entry(
    ai_showcase_entry_id: UUID,
    request: UpdateAiShowcaseEntryRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        UpdateAiShowcaseEntryUseCase,
        Depends(get_update_ai_showcase_entry_use_case),
    ],
) -> AiShowcaseEntryResponse:
    result = await use_case.execute(
        AiShowcasePresentationMapper.to_update_entry_command(
            ai_showcase_entry_id,
            request,
            actor_id=current_user.id,
        )
    )
    return AiShowcasePresentationMapper.to_entry_response(result)


@router.delete("/{ai_showcase_entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ai_showcase_entry(
    ai_showcase_entry_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        DeleteAiShowcaseEntryUseCase,
        Depends(get_delete_ai_showcase_entry_use_case),
    ],
) -> None:
    await use_case.execute(
        AiShowcasePresentationMapper.to_delete_entry_command(
            ai_showcase_entry_id,
            actor_id=current_user.id,
        )
    )


@router.post(
    "/{ai_showcase_entry_id}/publish",
    response_model=AiShowcaseEntryResponse,
)
async def publish_ai_showcase_entry(
    ai_showcase_entry_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        PublishAiShowcaseEntryUseCase,
        Depends(get_publish_ai_showcase_entry_use_case),
    ],
) -> AiShowcaseEntryResponse:
    result = await use_case.execute(
        AiShowcasePresentationMapper.to_publish_entry_command(
            ai_showcase_entry_id,
            actor_id=current_user.id,
        )
    )
    return AiShowcasePresentationMapper.to_entry_response(result)


@router.post(
    "/{ai_showcase_entry_id}/archive",
    response_model=AiShowcaseEntryResponse,
)
async def archive_ai_showcase_entry(
    ai_showcase_entry_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        ArchiveAiShowcaseEntryUseCase,
        Depends(get_archive_ai_showcase_entry_use_case),
    ],
) -> AiShowcaseEntryResponse:
    result = await use_case.execute(
        AiShowcasePresentationMapper.to_archive_entry_command(
            ai_showcase_entry_id,
            actor_id=current_user.id,
        )
    )
    return AiShowcasePresentationMapper.to_entry_response(result)
