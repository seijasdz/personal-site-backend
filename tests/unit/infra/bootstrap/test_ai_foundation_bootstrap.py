from core.config import clear_settings_cache
from infra.ai.mock.mock_ai_provider import MockAIProvider
from infra.ai.mock.mock_embedding_provider import MockEmbeddingProvider
from infra.ai.mock.mock_evaluation_provider import MockEvaluationProvider
from infra.ai.mock.mock_vector_store_provider import MockVectorStoreProvider
from infra.ai.noop.noop_ai_provider import NoOpAIProvider
from infra.ai.noop.noop_embedding_provider import NoOpEmbeddingProvider
from infra.ai.noop.noop_evaluation_provider import NoOpEvaluationProvider
from infra.ai.noop.noop_vector_store_provider import NoOpVectorStoreProvider
from infra.ai.placeholder.placeholder_ai_provider import PlaceholderAIProvider
from infra.bootstrap.ai_foundation import (
    bootstrap_ai_foundation,
    clear_ai_foundation_cache,
    get_ai_provider,
    get_embedding_provider,
    get_evaluation_provider,
    get_vector_store_provider,
    is_ai_enabled,
)


def test_bootstrap_ai_foundation_disabled_mode_uses_noop(monkeypatch) -> None:
    monkeypatch.setenv("AI_MODE", "disabled")
    clear_settings_cache()
    clear_ai_foundation_cache()

    bootstrap_ai_foundation()

    assert isinstance(get_ai_provider(), NoOpAIProvider)
    assert isinstance(get_embedding_provider(), NoOpEmbeddingProvider)
    assert isinstance(get_evaluation_provider(), NoOpEvaluationProvider)
    assert isinstance(get_vector_store_provider(), NoOpVectorStoreProvider)
    assert is_ai_enabled() is False

    clear_ai_foundation_cache()
    clear_settings_cache()


def test_bootstrap_ai_foundation_mock_mode_uses_mock_providers(monkeypatch) -> None:
    monkeypatch.setenv("AI_MODE", "mock")
    clear_settings_cache()
    clear_ai_foundation_cache()

    bootstrap_ai_foundation()

    assert isinstance(get_ai_provider(), MockAIProvider)
    assert isinstance(get_embedding_provider(), MockEmbeddingProvider)
    assert isinstance(get_evaluation_provider(), MockEvaluationProvider)
    assert isinstance(get_vector_store_provider(), MockVectorStoreProvider)
    assert is_ai_enabled() is True

    clear_ai_foundation_cache()
    clear_settings_cache()


def test_bootstrap_ai_foundation_local_mode_uses_placeholders(monkeypatch) -> None:
    monkeypatch.setenv("AI_MODE", "local")
    clear_settings_cache()
    clear_ai_foundation_cache()

    bootstrap_ai_foundation()

    provider = get_ai_provider()
    assert isinstance(provider, PlaceholderAIProvider)
    assert provider._mode == "local"  # noqa: SLF001
    assert is_ai_enabled() is True

    clear_ai_foundation_cache()
    clear_settings_cache()


def test_bootstrap_ai_foundation_cloud_mode_uses_placeholders(monkeypatch) -> None:
    monkeypatch.setenv("AI_MODE", "cloud")
    clear_settings_cache()
    clear_ai_foundation_cache()

    bootstrap_ai_foundation()

    provider = get_ai_provider()
    assert isinstance(provider, PlaceholderAIProvider)
    assert provider._mode == "cloud"  # noqa: SLF001

    clear_ai_foundation_cache()
    clear_settings_cache()


def test_disabled_mode_boots_without_api_keys_or_vector_db(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("AI_MODE", "disabled")
    clear_settings_cache()
    clear_ai_foundation_cache()

    bootstrap_ai_foundation()

    assert isinstance(get_ai_provider(), NoOpAIProvider)

    clear_ai_foundation_cache()
    clear_settings_cache()
