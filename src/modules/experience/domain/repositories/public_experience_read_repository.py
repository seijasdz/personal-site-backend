from abc import ABC, abstractmethod

from core.database.pagination import PageRequest, PaginatedResult
from modules.experience.domain.read_models.public_experience_read_models import (
    PublicExperienceListItemReadModel,
)


class PublicExperienceReadRepository(ABC):
    @abstractmethod
    async def list_entries(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[PublicExperienceListItemReadModel]: ...
