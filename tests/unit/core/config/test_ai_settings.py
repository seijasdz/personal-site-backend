from core.config import clear_settings_cache
from tests.helpers.settings import make_test_settings


def test_settings_default_ai_mode_is_disabled() -> None:
    settings = make_test_settings()

    assert settings.ai_mode.value == "disabled"
    assert settings.ai_provider is None
    assert settings.embedding_provider is None
    assert settings.vector_store_provider is None
    assert settings.evaluation_provider is None


def test_settings_accepts_optional_provider_names() -> None:
    settings = make_test_settings(
        ai_mode="mock",
        ai_provider="mock-ai",
        embedding_provider="mock-embeddings",
        vector_store_provider="mock-vector-store",
        evaluation_provider="mock-evaluation",
    )

    assert settings.ai_mode.value == "mock"
    assert settings.ai_provider == "mock-ai"
    assert settings.embedding_provider == "mock-embeddings"
    assert settings.vector_store_provider == "mock-vector-store"
    assert settings.evaluation_provider == "mock-evaluation"

    clear_settings_cache()
