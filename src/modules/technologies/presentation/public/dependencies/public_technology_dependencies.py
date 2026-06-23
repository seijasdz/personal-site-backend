from infra.bootstrap.technologies import (
    build_get_public_technology_by_slug_use_case,
    build_list_public_technologies_use_case,
)
from modules.technologies.application.use_cases.public_technology_use_cases import (
    GetPublicTechnologyBySlugUseCase,
    ListPublicTechnologiesUseCase,
)


def get_list_public_technologies_use_case() -> ListPublicTechnologiesUseCase:
    return build_list_public_technologies_use_case()


def get_get_public_technology_by_slug_use_case() -> GetPublicTechnologyBySlugUseCase:
    return build_get_public_technology_by_slug_use_case()
