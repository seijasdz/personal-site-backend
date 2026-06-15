from infra.bootstrap.services import (
    build_create_service_use_case,
    build_delete_service_use_case,
    build_get_service_use_case,
    build_list_services_use_case,
    build_update_service_use_case,
)
from modules.services.application.use_cases.create_service_use_case import (
    CreateServiceUseCase,
)
from modules.services.application.use_cases.delete_service_use_case import (
    DeleteServiceUseCase,
)
from modules.services.application.use_cases.service_query_use_cases import (
    GetServiceUseCase,
    ListServicesUseCase,
)
from modules.services.application.use_cases.update_service_use_case import (
    UpdateServiceUseCase,
)


async def get_create_service_use_case() -> CreateServiceUseCase:
    return build_create_service_use_case()


async def get_update_service_use_case() -> UpdateServiceUseCase:
    return build_update_service_use_case()


async def get_delete_service_use_case() -> DeleteServiceUseCase:
    return build_delete_service_use_case()


async def get_get_service_use_case() -> GetServiceUseCase:
    return build_get_service_use_case()


async def get_list_services_use_case() -> ListServicesUseCase:
    return build_list_services_use_case()
