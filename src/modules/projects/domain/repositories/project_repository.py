from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.projects.domain.entities.project import Project


class ProjectRepository(ABC):
    @abstractmethod
    async def get_by_id(self, project_id: UUID) -> Project | None: ...

    @abstractmethod
    async def get_by_slug(self, slug: str) -> Project | None: ...

    @abstractmethod
    async def exists(self, project_id: UUID) -> bool: ...

    @abstractmethod
    async def list_projects(
        self, page_request: PageRequest
    ) -> PaginatedResult[Project]: ...

    @abstractmethod
    async def save(self, project: Project) -> None: ...
