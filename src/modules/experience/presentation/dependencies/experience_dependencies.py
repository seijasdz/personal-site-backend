from infra.bootstrap.experience import (
    build_create_experience_entry_use_case,
    build_delete_experience_entry_use_case,
    build_get_experience_entry_use_case,
    build_list_experience_entries_use_case,
    build_update_experience_entry_use_case,
)
from modules.experience.application.use_cases.create_experience_entry_use_case import (
    CreateExperienceEntryUseCase,
)
from modules.experience.application.use_cases.delete_experience_entry_use_case import (
    DeleteExperienceEntryUseCase,
)
from modules.experience.application.use_cases.experience_query_use_cases import (
    GetExperienceEntryUseCase,
    ListExperienceEntriesUseCase,
)
from modules.experience.application.use_cases.update_experience_entry_use_case import (
    UpdateExperienceEntryUseCase,
)


async def get_create_experience_entry_use_case() -> CreateExperienceEntryUseCase:
    return build_create_experience_entry_use_case()


async def get_update_experience_entry_use_case() -> UpdateExperienceEntryUseCase:
    return build_update_experience_entry_use_case()


async def get_delete_experience_entry_use_case() -> DeleteExperienceEntryUseCase:
    return build_delete_experience_entry_use_case()


async def get_get_experience_entry_use_case() -> GetExperienceEntryUseCase:
    return build_get_experience_entry_use_case()


async def get_list_experience_entries_use_case() -> ListExperienceEntriesUseCase:
    return build_list_experience_entries_use_case()
