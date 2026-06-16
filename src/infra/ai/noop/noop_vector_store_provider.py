from core.ai.ports.vector_store_provider import VectorStoreProvider
from core.ai.types import VectorSearchResult


class NoOpVectorStoreProvider(VectorStoreProvider):
    async def upsert(
        self,
        *,
        collection: str,
        ids: list[str],
        vectors: list[list[float]],
        metadata: list[dict[str, str]] | None = None,
    ) -> None:
        _ = collection
        _ = ids
        _ = vectors
        _ = metadata

    async def search(
        self,
        *,
        collection: str,
        vector: list[float],
        limit: int = 5,
    ) -> list[VectorSearchResult]:
        _ = collection
        _ = vector
        _ = limit
        return []

    async def delete(self, *, collection: str, ids: list[str]) -> None:
        _ = collection
        _ = ids

    async def health_check(self) -> bool:
        return True
