from infra.bootstrap.architecture import (
    build_get_public_architecture_entry_by_slug_use_case,
    build_get_public_related_architecture_entries_use_case,
    build_list_public_architecture_entries_use_case,
)
from modules.architecture.application.use_cases.get_public_related_architecture_entries_use_case import (  # noqa: E501
    GetPublicRelatedArchitectureEntriesUseCase,
)
from modules.architecture.application.use_cases.public_architecture_entry_use_cases import (  # noqa: E501
    GetPublicArchitectureEntryBySlugUseCase,
    ListPublicArchitectureEntriesUseCase,
)


def get_list_public_architecture_entries_use_case() -> (
    ListPublicArchitectureEntriesUseCase
):
    return build_list_public_architecture_entries_use_case()


def get_get_public_architecture_entry_by_slug_use_case() -> (
    GetPublicArchitectureEntryBySlugUseCase
):
    return build_get_public_architecture_entry_by_slug_use_case()


def get_get_public_related_architecture_entries_use_case() -> (
    GetPublicRelatedArchitectureEntriesUseCase
):
    return build_get_public_related_architecture_entries_use_case()
