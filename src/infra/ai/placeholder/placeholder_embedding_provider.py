from core.ai.exceptions import AIProviderNotConfiguredError
from core.ai.ports.embedding_provider import EmbeddingProvider


class PlaceholderEmbeddingProvider(EmbeddingProvider):
    def __init__(self, *, mode: str) -> None:
        self._mode = mode

    async def generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        _ = texts
        raise AIProviderNotConfiguredError(
            f"Embedding provider is not configured for mode={self._mode}."
        )

    async def health_check(self) -> bool:
        return False
