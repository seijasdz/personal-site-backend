from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.certifications.domain.entities.certification import Certification


class CertificationRepository(ABC):
    @abstractmethod
    async def get_by_id(self, certification_id: UUID) -> Certification | None: ...

    @abstractmethod
    async def get_by_slug(self, slug: str) -> Certification | None: ...

    @abstractmethod
    async def list_certifications(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[Certification]: ...

    @abstractmethod
    async def save(self, certification: Certification) -> None: ...

    @abstractmethod
    async def delete(self, certification_id: UUID) -> None: ...
