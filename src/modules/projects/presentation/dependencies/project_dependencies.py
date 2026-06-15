from infra.bootstrap.projects import (
    build_archive_project_use_case,
    build_create_project_use_case,
    build_delete_project_use_case,
    build_get_project_use_case,
    build_list_projects_use_case,
    build_publish_project_use_case,
    build_update_project_use_case,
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


def get_create_project_use_case() -> CreateProjectUseCase:
    return build_create_project_use_case()


def get_update_project_use_case() -> UpdateProjectUseCase:
    return build_update_project_use_case()


def get_delete_project_use_case() -> DeleteProjectUseCase:
    return build_delete_project_use_case()


def get_publish_project_use_case() -> PublishProjectUseCase:
    return build_publish_project_use_case()


def get_archive_project_use_case() -> ArchiveProjectUseCase:
    return build_archive_project_use_case()


def get_get_project_use_case() -> GetProjectUseCase:
    return build_get_project_use_case()


def get_list_projects_use_case() -> ListProjectsUseCase:
    return build_list_projects_use_case()
