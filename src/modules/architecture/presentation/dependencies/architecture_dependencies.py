from infra.bootstrap.architecture import (
    build_archive_architecture_entry_use_case,
    build_create_architecture_entry_use_case,
    build_delete_architecture_entry_use_case,
    build_get_architecture_entry_by_slug_use_case,
    build_get_architecture_entry_use_case,
    build_list_architecture_entries_use_case,
    build_publish_architecture_entry_use_case,
    build_update_architecture_entry_use_case,
)
from modules.architecture.application.use_cases.architecture_entry_query_use_cases import (  # noqa: E501
    GetArchitectureEntryBySlugUseCase,
    GetArchitectureEntryUseCase,
    ListArchitectureEntriesUseCase,
)
from modules.architecture.application.use_cases.archive_architecture_entry_use_case import (  # noqa: E501
    ArchiveArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.create_architecture_entry_use_case import (  # noqa: E501
    CreateArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.delete_architecture_entry_use_case import (  # noqa: E501
    DeleteArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.publish_architecture_entry_use_case import (  # noqa: E501
    PublishArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.update_architecture_entry_use_case import (  # noqa: E501
    UpdateArchitectureEntryUseCase,
)


def get_create_architecture_entry_use_case() -> CreateArchitectureEntryUseCase:
    return build_create_architecture_entry_use_case()


def get_update_architecture_entry_use_case() -> UpdateArchitectureEntryUseCase:
    return build_update_architecture_entry_use_case()


def get_delete_architecture_entry_use_case() -> DeleteArchitectureEntryUseCase:
    return build_delete_architecture_entry_use_case()


def get_publish_architecture_entry_use_case() -> PublishArchitectureEntryUseCase:
    return build_publish_architecture_entry_use_case()


def get_archive_architecture_entry_use_case() -> ArchiveArchitectureEntryUseCase:
    return build_archive_architecture_entry_use_case()


def get_get_architecture_entry_use_case() -> GetArchitectureEntryUseCase:
    return build_get_architecture_entry_use_case()


def get_get_architecture_entry_by_slug_use_case() -> GetArchitectureEntryBySlugUseCase:
    return build_get_architecture_entry_by_slug_use_case()


def get_list_architecture_entries_use_case() -> ListArchitectureEntriesUseCase:
    return build_list_architecture_entries_use_case()
