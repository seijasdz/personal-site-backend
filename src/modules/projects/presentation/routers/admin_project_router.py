from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from modules.auth.presentation.models.current_user import CurrentUser
from modules.projects.application.queries.project_queries import (
    GetProjectQuery,
    ListProjectsQuery,
)
from modules.projects.application.use_cases.archive_project_use_case import (
    ArchiveProjectUseCase,
)
from modules.projects.application.use_cases.create_project_use_case import (
    CreateProjectUseCase,
)
from modules.projects.application.use_cases.delete_project_use_case import (
    DeleteProjectUseCase,
)
from modules.projects.application.use_cases.project_query_use_cases import (
    GetProjectUseCase,
    ListProjectsUseCase,
)
from modules.projects.application.use_cases.publish_project_use_case import (
    PublishProjectUseCase,
)
from modules.projects.application.use_cases.update_project_use_case import (
    UpdateProjectUseCase,
)
from modules.projects.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.projects.presentation.dependencies.project_dependencies import (  # noqa: E501
    get_archive_project_use_case,
    get_create_project_use_case,
    get_delete_project_use_case,
    get_get_project_use_case,
    get_list_projects_use_case,
    get_publish_project_use_case,
    get_update_project_use_case,
)
from modules.projects.presentation.mappers.project_presentation_mapper import (  # noqa: E501
    ProjectPresentationMapper,
)
from modules.projects.presentation.requests.project_requests import (
    CreateProjectRequest,
    UpdateProjectRequest,
)
from modules.projects.presentation.responses.project_responses import (
    ProjectListResponse,
    ProjectResponse,
)

router = APIRouter(prefix="/admin/projects", tags=["admin-projects"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ProjectResponse)
async def create_project(
    request: CreateProjectRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[CreateProjectUseCase, Depends(get_create_project_use_case)],
) -> ProjectResponse:
    result = await use_case.execute(
        ProjectPresentationMapper.to_create_command(
            request,
            actor_id=current_user.id,
        )
    )
    return ProjectPresentationMapper.to_project_response(result)


@router.get("", response_model=ProjectListResponse)
async def list_projects(
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[ListProjectsUseCase, Depends(get_list_projects_use_case)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ProjectListResponse:
    _ = current_user
    result = await use_case.execute(ListProjectsQuery(page=page, page_size=page_size))
    return ProjectPresentationMapper.to_list_response(result)


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[GetProjectUseCase, Depends(get_get_project_use_case)],
) -> ProjectResponse:
    _ = current_user
    result = await use_case.execute(GetProjectQuery(project_id=project_id))
    return ProjectPresentationMapper.to_project_response(result)


@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    request: UpdateProjectRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[UpdateProjectUseCase, Depends(get_update_project_use_case)],
) -> ProjectResponse:
    result = await use_case.execute(
        ProjectPresentationMapper.to_update_command(
            project_id,
            request,
            actor_id=current_user.id,
        )
    )
    return ProjectPresentationMapper.to_project_response(result)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[DeleteProjectUseCase, Depends(get_delete_project_use_case)],
) -> None:
    await use_case.execute(
        ProjectPresentationMapper.to_delete_command(
            project_id,
            actor_id=current_user.id,
        )
    )


@router.post("/{project_id}/publish", response_model=ProjectResponse)
async def publish_project(
    project_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[PublishProjectUseCase, Depends(get_publish_project_use_case)],
) -> ProjectResponse:
    result = await use_case.execute(
        ProjectPresentationMapper.to_publish_command(
            project_id,
            actor_id=current_user.id,
        )
    )
    return ProjectPresentationMapper.to_project_response(result)


@router.post("/{project_id}/archive", response_model=ProjectResponse)
async def archive_project(
    project_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[ArchiveProjectUseCase, Depends(get_archive_project_use_case)],
) -> ProjectResponse:
    result = await use_case.execute(
        ProjectPresentationMapper.to_archive_command(
            project_id,
            actor_id=current_user.id,
        )
    )
    return ProjectPresentationMapper.to_project_response(result)
