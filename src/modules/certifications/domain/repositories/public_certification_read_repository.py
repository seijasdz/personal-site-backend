from abc import ABC, abstractmethod

from core.database.pagination import PageRequest, PaginatedResult
from modules.certifications.domain.read_models.public_certification_read_models import (
    PublicCertificationListFilters,
    PublicCertificationListItemReadModel,
)


class PublicCertificationReadRepository(ABC):
    @abstractmethod
    async def list_certifications(
        self,
        page_request: PageRequest,
        filters: PublicCertificationListFilters,
    ) -> PaginatedResult[PublicCertificationListItemReadModel]: ...
