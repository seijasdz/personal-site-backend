

from infra.bootstrap.technologies import (
    build_create_technology_use_case,
    build_delete_technology_use_case,
    build_get_technology_use_case,
    build_list_technologies_use_case,
    build_update_technology_use_case,
)
from modules.technologies.application.use_cases.create_technology_use_case import (
    CreateTechnologyUseCase,
)
from modules.technologies.application.use_cases.delete_technology_use_case import (
    DeleteTechnologyUseCase,
)
from modules.technologies.application.use_cases.technology_query_use_cases import (
    GetTechnologyUseCase,
    ListTechnologiesUseCase,
)
from modules.technologies.application.use_cases.update_technology_use_case import (
    UpdateTechnologyUseCase,
)


async def get_create_technology_use_case() -> CreateTechnologyUseCase:
    return build_create_technology_use_case()


async def get_update_technology_use_case() -> UpdateTechnologyUseCase:
    return build_update_technology_use_case()


async def get_delete_technology_use_case() -> DeleteTechnologyUseCase:
    return build_delete_technology_use_case()


async def get_get_technology_use_case() -> GetTechnologyUseCase:
    return build_get_technology_use_case()


async def get_list_technologies_use_case() -> ListTechnologiesUseCase:
    return build_list_technologies_use_case()
