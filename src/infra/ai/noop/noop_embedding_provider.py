from core.ai.ports.embedding_provider import EmbeddingProvider


class NoOpEmbeddingProvider(EmbeddingProvider):
    async def generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        return [[] for _ in texts]

    async def health_check(self) -> bool:
        return True
