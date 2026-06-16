from infra.bootstrap.ai import (
    build_get_public_ai_showcase_entry_by_slug_use_case,
    build_get_public_related_ai_showcase_entries_use_case,
    build_list_public_ai_showcase_entries_use_case,
)
from modules.ai.application.use_cases.get_public_related_ai_showcase_entries_use_case import (  # noqa: E501
    GetPublicRelatedAiShowcaseEntriesUseCase,
)
from modules.ai.application.use_cases.public_ai_showcase_entry_use_cases import (
    GetPublicAiShowcaseEntryBySlugUseCase,
    ListPublicAiShowcaseEntriesUseCase,
)


def get_list_public_ai_showcase_entries_use_case() -> (
    ListPublicAiShowcaseEntriesUseCase
):
    return build_list_public_ai_showcase_entries_use_case()


def get_get_public_ai_showcase_entry_by_slug_use_case() -> (
    GetPublicAiShowcaseEntryBySlugUseCase
):
    return build_get_public_ai_showcase_entry_by_slug_use_case()


def get_get_public_related_ai_showcase_entries_use_case() -> (
    GetPublicRelatedAiShowcaseEntriesUseCase
):
    return build_get_public_related_ai_showcase_entries_use_case()
