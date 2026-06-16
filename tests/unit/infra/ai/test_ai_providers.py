import pytest

from core.ai.exceptions import AIProviderNotConfiguredError
from core.ai.ports.ai_provider import AIProvider
from core.ai.ports.embedding_provider import EmbeddingProvider
from core.ai.ports.evaluation_provider import EvaluationProvider
from core.ai.ports.vector_store_provider import VectorStoreProvider
from infra.ai.mock.mock_ai_provider import MockAIProvider
from infra.ai.mock.mock_embedding_provider import MockEmbeddingProvider
from infra.ai.mock.mock_evaluation_provider import MockEvaluationProvider
from infra.ai.mock.mock_vector_store_provider import MockVectorStoreProvider
from infra.ai.noop.noop_ai_provider import NoOpAIProvider
from infra.ai.noop.noop_embedding_provider import NoOpEmbeddingProvider
from infra.ai.noop.noop_evaluation_provider import NoOpEvaluationProvider
from infra.ai.noop.noop_vector_store_provider import NoOpVectorStoreProvider
from infra.ai.placeholder.placeholder_ai_provider import PlaceholderAIProvider


@pytest.mark.asyncio
async def test_noop_ai_provider_returns_empty_text() -> None:
    provider: AIProvider = NoOpAIProvider()

    result = await provider.generate_text("hello")

    assert result == ""
    assert await provider.health_check() is True


@pytest.mark.asyncio
async def test_noop_embedding_provider_returns_empty_vectors() -> None:
    provider: EmbeddingProvider = NoOpEmbeddingProvider()

    result = await provider.generate_embeddings(["a", "b"])

    assert result == [[], []]
    assert await provider.health_check() is True


@pytest.mark.asyncio
async def test_noop_evaluation_provider_returns_default_result() -> None:
    provider: EvaluationProvider = NoOpEvaluationProvider()

    result = await provider.evaluate(input_text="in", output_text="out")

    assert result.score == 0.0
    assert result.passed is False
    assert await provider.health_check() is True


@pytest.mark.asyncio
async def test_noop_vector_store_provider_is_safe() -> None:
    provider: VectorStoreProvider = NoOpVectorStoreProvider()

    await provider.upsert(
        collection="docs",
        ids=["1"],
        vectors=[[0.1, 0.2]],
    )
    results = await provider.search(collection="docs", vector=[0.1, 0.2])
    await provider.delete(collection="docs", ids=["1"])

    assert results == []
    assert await provider.health_check() is True


@pytest.mark.asyncio
async def test_mock_ai_provider_returns_deterministic_response() -> None:
    provider = MockAIProvider()

    first = await provider.generate_text("hello", context={"lang": "en"})
    second = await provider.generate_text("hello", context={"lang": "en"})

    assert first == second
    assert first.startswith("[mock-response]")


@pytest.mark.asyncio
async def test_mock_embedding_provider_returns_deterministic_vectors() -> None:
    provider = MockEmbeddingProvider()

    first = await provider.generate_embeddings(["alpha"])
    second = await provider.generate_embeddings(["alpha"])

    assert first == second
    assert len(first[0]) == 8


@pytest.mark.asyncio
async def test_mock_evaluation_provider_returns_repeatable_result() -> None:
    provider = MockEvaluationProvider()

    result = await provider.evaluate(input_text="question", output_text="answer")

    assert result.score == 1.0
    assert result.passed is True
    assert result.details["mode"] == "mock"


@pytest.mark.asyncio
async def test_mock_vector_store_provider_supports_upsert_and_search() -> None:
    provider = MockVectorStoreProvider()
    vector = [1.0, 0.0, 0.0]

    await provider.upsert(
        collection="docs",
        ids=["doc-1"],
        vectors=[vector],
        metadata=[{"title": "Doc"}],
    )
    results = await provider.search(collection="docs", vector=vector, limit=1)

    assert len(results) == 1
    assert results[0].id == "doc-1"
    assert results[0].score == pytest.approx(1.0)
    assert results[0].metadata["title"] == "Doc"


@pytest.mark.asyncio
async def test_placeholder_provider_raises_on_use() -> None:
    provider = PlaceholderAIProvider(mode="cloud")

    assert await provider.health_check() is False
    with pytest.raises(AIProviderNotConfiguredError, match="mode=cloud"):
        await provider.generate_text("hello")
