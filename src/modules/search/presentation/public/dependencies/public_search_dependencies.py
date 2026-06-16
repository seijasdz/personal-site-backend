from infra.bootstrap.search import build_public_search_use_case
from modules.search.application.use_cases.public_search_use_case import (
    PublicSearchUseCase,
)


def get_public_search_use_case() -> PublicSearchUseCase:
    return build_public_search_use_case()
