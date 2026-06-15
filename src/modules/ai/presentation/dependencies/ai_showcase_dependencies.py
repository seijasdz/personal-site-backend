from infra.bootstrap.ai import (
    build_archive_ai_showcase_entry_use_case,
    build_create_ai_showcase_entry_use_case,
    build_delete_ai_showcase_entry_use_case,
    build_get_ai_showcase_entry_by_slug_use_case,
    build_get_ai_showcase_entry_use_case,
    build_list_ai_showcase_entries_use_case,
    build_publish_ai_showcase_entry_use_case,
    build_update_ai_showcase_entry_use_case,
)
from modules.ai.application.use_cases.ai_showcase_entry_query_use_cases import (  # noqa: E501
    GetAiShowcaseEntryBySlugUseCase,
    GetAiShowcaseEntryUseCase,
    ListAiShowcaseEntriesUseCase,
)
from modules.ai.application.use_cases.archive_ai_showcase_entry_use_case import (  # noqa: E501
    ArchiveAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.create_ai_showcase_entry_use_case import (  # noqa: E501
    CreateAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.delete_ai_showcase_entry_use_case import (  # noqa: E501
    DeleteAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.publish_ai_showcase_entry_use_case import (  # noqa: E501
    PublishAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.update_ai_showcase_entry_use_case import (  # noqa: E501
    UpdateAiShowcaseEntryUseCase,
)


def get_create_ai_showcase_entry_use_case() -> CreateAiShowcaseEntryUseCase:
    return build_create_ai_showcase_entry_use_case()


def get_update_ai_showcase_entry_use_case() -> UpdateAiShowcaseEntryUseCase:
    return build_update_ai_showcase_entry_use_case()


def get_delete_ai_showcase_entry_use_case() -> DeleteAiShowcaseEntryUseCase:
    return build_delete_ai_showcase_entry_use_case()


def get_publish_ai_showcase_entry_use_case() -> PublishAiShowcaseEntryUseCase:
    return build_publish_ai_showcase_entry_use_case()


def get_archive_ai_showcase_entry_use_case() -> ArchiveAiShowcaseEntryUseCase:
    return build_archive_ai_showcase_entry_use_case()


def get_get_ai_showcase_entry_use_case() -> GetAiShowcaseEntryUseCase:
    return build_get_ai_showcase_entry_use_case()


def get_get_ai_showcase_entry_by_slug_use_case() -> GetAiShowcaseEntryBySlugUseCase:
    return build_get_ai_showcase_entry_by_slug_use_case()


def get_list_ai_showcase_entries_use_case() -> ListAiShowcaseEntriesUseCase:
    return build_list_ai_showcase_entries_use_case()
