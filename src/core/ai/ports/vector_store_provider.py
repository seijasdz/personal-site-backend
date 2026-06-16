from abc import ABC, abstractmethod

from core.ai.types import VectorSearchResult


class VectorStoreProvider(ABC):
    @abstractmethod
    async def upsert(
        self,
        *,
        collection: str,
        ids: list[str],
        vectors: list[list[float]],
        metadata: list[dict[str, str]] | None = None,
    ) -> None: ...

    @abstractmethod
    async def search(
        self,
        *,
        collection: str,
        vector: list[float],
        limit: int = 5,
    ) -> list[VectorSearchResult]: ...

    @abstractmethod
    async def delete(self, *, collection: str, ids: list[str]) -> None: ...

    @abstractmethod
    async def health_check(self) -> bool: ...
