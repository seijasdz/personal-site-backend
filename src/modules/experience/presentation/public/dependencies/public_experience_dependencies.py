from infra.bootstrap.experience import build_list_public_experiences_use_case
from modules.experience.application.use_cases.public_experience_use_cases import (
    ListPublicExperiencesUseCase,
)


def get_list_public_experiences_use_case() -> ListPublicExperiencesUseCase:
    return build_list_public_experiences_use_case()
