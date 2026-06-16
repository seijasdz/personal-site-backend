import hashlib

from core.ai.ports.embedding_provider import EmbeddingProvider

_MOCK_EMBEDDING_DIMENSION = 8


def _deterministic_embedding(text: str) -> list[float]:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    return [
        round(digest[index] / 255, 6)
        for index in range(_MOCK_EMBEDDING_DIMENSION)
    ]


class MockEmbeddingProvider(EmbeddingProvider):
    async def generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        return [_deterministic_embedding(text) for text in texts]

    async def health_check(self) -> bool:
        return True
