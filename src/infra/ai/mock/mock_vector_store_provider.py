from core.ai.ports.vector_store_provider import VectorStoreProvider
from core.ai.types import VectorSearchResult


class MockVectorStoreProvider(VectorStoreProvider):
    def __init__(self) -> None:
        self._collections: dict[str, dict[str, tuple[list[float], dict[str, str]]]] = {}

    async def upsert(
        self,
        *,
        collection: str,
        ids: list[str],
        vectors: list[list[float]],
        metadata: list[dict[str, str]] | None = None,
    ) -> None:
        store = self._collections.setdefault(collection, {})
        resolved_metadata = metadata or [{} for _ in ids]
        for index, item_id in enumerate(ids):
            store[item_id] = (
                vectors[index],
                resolved_metadata[index],
            )

    async def search(
        self,
        *,
        collection: str,
        vector: list[float],
        limit: int = 5,
    ) -> list[VectorSearchResult]:
        store = self._collections.get(collection, {})
        results: list[VectorSearchResult] = []
        for item_id, (stored_vector, metadata) in store.items():
            score = _cosine_similarity(vector, stored_vector)
            results.append(
                VectorSearchResult(id=item_id, score=score, metadata=metadata)
            )
        results.sort(key=lambda item: item.score, reverse=True)
        return results[:limit]

    async def delete(self, *, collection: str, ids: list[str]) -> None:
        store = self._collections.get(collection, {})
        for item_id in ids:
            store.pop(item_id, None)

    async def health_check(self) -> bool:
        return True


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    dot_product = sum(a * b for a, b in zip(left, right, strict=True))
    left_norm = sum(value * value for value in left) ** 0.5
    right_norm = sum(value * value for value in right) ** 0.5
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return round(dot_product / (left_norm * right_norm), 6)
