from abc import ABC, abstractmethod
from uuid import UUID

from modules.search.domain.read_models.discovery_candidate import DiscoveryCandidate
from modules.search.domain.read_models.related_content_result import (
    RelatedContentResult,
)


class ProjectDiscoveryRepository(ABC):
    @abstractmethod
    async def get_manual_related_projects(
        self,
        project_id: UUID,
        *,
        limit: int,
    ) -> list[RelatedContentResult]: ...

    @abstractmethod
    async def get_similar_project_candidates(
        self,
        project_id: UUID,
        *,
        limit: int,
    ) -> list[DiscoveryCandidate]: ...


class BlogDiscoveryRepository(ABC):
    @abstractmethod
    async def get_manual_related_posts(
        self,
        blog_post_id: UUID,
        *,
        limit: int,
    ) -> list[RelatedContentResult]: ...

    @abstractmethod
    async def get_similar_post_candidates(
        self,
        blog_post_id: UUID,
        *,
        limit: int,
    ) -> list[DiscoveryCandidate]: ...


class ArchitectureDiscoveryRepository(ABC):
    @abstractmethod
    async def get_manual_related_entries(
        self,
        architecture_entry_id: UUID,
        *,
        limit: int,
    ) -> list[RelatedContentResult]: ...

    @abstractmethod
    async def get_similar_entry_candidates(
        self,
        architecture_entry_id: UUID,
        *,
        limit: int,
    ) -> list[DiscoveryCandidate]: ...


class AiShowcaseDiscoveryRepository(ABC):
    @abstractmethod
    async def get_manual_related_entries(
        self,
        ai_showcase_entry_id: UUID,
        *,
        limit: int,
    ) -> list[RelatedContentResult]: ...

    @abstractmethod
    async def get_similar_entry_candidates(
        self,
        ai_showcase_entry_id: UUID,
        *,
        limit: int,
    ) -> list[DiscoveryCandidate]: ...
