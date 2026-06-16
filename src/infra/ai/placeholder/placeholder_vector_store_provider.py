from core.ai.exceptions import AIProviderNotConfiguredError
from core.ai.ports.vector_store_provider import VectorStoreProvider
from core.ai.types import VectorSearchResult


class PlaceholderVectorStoreProvider(VectorStoreProvider):
    def __init__(self, *, mode: str) -> None:
        self._mode = mode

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
        raise AIProviderNotConfiguredError(
            f"Vector store provider is not configured for mode={self._mode}."
        )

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
        raise AIProviderNotConfiguredError(
            f"Vector store provider is not configured for mode={self._mode}."
        )

    async def delete(self, *, collection: str, ids: list[str]) -> None:
        _ = collection
        _ = ids
        raise AIProviderNotConfiguredError(
            f"Vector store provider is not configured for mode={self._mode}."
        )

    async def health_check(self) -> bool:
        return False
