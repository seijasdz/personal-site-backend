from functools import lru_cache

from core.ai.mode import AIMode
from core.ai.ports.ai_provider import AIProvider
from core.ai.ports.embedding_provider import EmbeddingProvider
from core.ai.ports.evaluation_provider import EvaluationProvider
from core.ai.ports.vector_store_provider import VectorStoreProvider
from core.config import Settings, load_settings
from infra.ai.mock.mock_ai_provider import MockAIProvider
from infra.ai.mock.mock_embedding_provider import MockEmbeddingProvider
from infra.ai.mock.mock_evaluation_provider import MockEvaluationProvider
from infra.ai.mock.mock_vector_store_provider import MockVectorStoreProvider
from infra.ai.noop.noop_ai_provider import NoOpAIProvider
from infra.ai.noop.noop_embedding_provider import NoOpEmbeddingProvider
from infra.ai.noop.noop_evaluation_provider import NoOpEvaluationProvider
from infra.ai.noop.noop_vector_store_provider import NoOpVectorStoreProvider
from infra.ai.placeholder.placeholder_ai_provider import PlaceholderAIProvider
from infra.ai.placeholder.placeholder_embedding_provider import (
    PlaceholderEmbeddingProvider,
)
from infra.ai.placeholder.placeholder_evaluation_provider import (
    PlaceholderEvaluationProvider,
)
from infra.ai.placeholder.placeholder_vector_store_provider import (
    PlaceholderVectorStoreProvider,
)


def _resolve_mode(settings: Settings | None = None) -> AIMode:
    resolved_settings = settings or load_settings()
    return resolved_settings.ai_mode


@lru_cache
def get_ai_provider() -> AIProvider:
    mode = _resolve_mode()
    if mode == AIMode.DISABLED:
        return NoOpAIProvider()
    if mode == AIMode.MOCK:
        return MockAIProvider()
    if mode == AIMode.LOCAL:
        return PlaceholderAIProvider(mode=mode.value)
    return PlaceholderAIProvider(mode=mode.value)


@lru_cache
def get_embedding_provider() -> EmbeddingProvider:
    mode = _resolve_mode()
    if mode == AIMode.DISABLED:
        return NoOpEmbeddingProvider()
    if mode == AIMode.MOCK:
        return MockEmbeddingProvider()
    if mode == AIMode.LOCAL:
        return PlaceholderEmbeddingProvider(mode=mode.value)
    return PlaceholderEmbeddingProvider(mode=mode.value)


@lru_cache
def get_evaluation_provider() -> EvaluationProvider:
    mode = _resolve_mode()
    if mode == AIMode.DISABLED:
        return NoOpEvaluationProvider()
    if mode == AIMode.MOCK:
        return MockEvaluationProvider()
    if mode == AIMode.LOCAL:
        return PlaceholderEvaluationProvider(mode=mode.value)
    return PlaceholderEvaluationProvider(mode=mode.value)


@lru_cache
def get_vector_store_provider() -> VectorStoreProvider:
    mode = _resolve_mode()
    if mode == AIMode.DISABLED:
        return NoOpVectorStoreProvider()
    if mode == AIMode.MOCK:
        return MockVectorStoreProvider()
    if mode == AIMode.LOCAL:
        return PlaceholderVectorStoreProvider(mode=mode.value)
    return PlaceholderVectorStoreProvider(mode=mode.value)


def bootstrap_ai_foundation(settings: Settings | None = None) -> None:
    resolved_settings = settings or load_settings()
    _ = resolved_settings
    get_ai_provider()
    get_embedding_provider()
    get_evaluation_provider()
    get_vector_store_provider()


def is_ai_enabled(settings: Settings | None = None) -> bool:
    resolved_settings = settings or load_settings()
    return resolved_settings.ai_mode is not AIMode.DISABLED


def clear_ai_foundation_cache() -> None:
    get_ai_provider.cache_clear()
    get_embedding_provider.cache_clear()
    get_evaluation_provider.cache_clear()
    get_vector_store_provider.cache_clear()
