from infra.bootstrap.certifications import (
    build_create_certification_use_case,
    build_delete_certification_use_case,
    build_get_certification_use_case,
    build_list_certifications_use_case,
    build_update_certification_use_case,
)
from modules.certifications.application.use_cases.certification_query_use_cases import (
    GetCertificationUseCase,
    ListCertificationsUseCase,
)
from modules.certifications.application.use_cases.create_certification_use_case import (
    CreateCertificationUseCase,
)
from modules.certifications.application.use_cases.delete_certification_use_case import (
    DeleteCertificationUseCase,
)
from modules.certifications.application.use_cases.update_certification_use_case import (
    UpdateCertificationUseCase,
)


async def get_create_certification_use_case() -> CreateCertificationUseCase:
    return build_create_certification_use_case()


async def get_update_certification_use_case() -> UpdateCertificationUseCase:
    return build_update_certification_use_case()


async def get_delete_certification_use_case() -> DeleteCertificationUseCase:
    return build_delete_certification_use_case()


async def get_get_certification_use_case() -> GetCertificationUseCase:
    return build_get_certification_use_case()


async def get_list_certifications_use_case() -> ListCertificationsUseCase:
    return build_list_certifications_use_case()
