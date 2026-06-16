from infra.bootstrap.projects import (
    build_get_public_project_by_slug_use_case,
    build_get_public_related_projects_use_case,
    build_list_public_projects_use_case,
)
from modules.projects.application.use_cases.get_public_related_projects_use_case import (
    GetPublicRelatedProjectsUseCase,
)
from modules.projects.application.use_cases.public_project_use_cases import (
    GetPublicProjectBySlugUseCase,
    ListPublicProjectsUseCase,
)


def get_list_public_projects_use_case() -> ListPublicProjectsUseCase:
    return build_list_public_projects_use_case()


def get_get_public_project_by_slug_use_case() -> GetPublicProjectBySlugUseCase:
    return build_get_public_project_by_slug_use_case()


def get_get_public_related_projects_use_case() -> GetPublicRelatedProjectsUseCase:
    return build_get_public_related_projects_use_case()
