from datetime import UTC, datetime

from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.discovery_candidate import DiscoveryCandidate
from modules.search.domain.read_models.related_content_result import RelatedContentResult
from modules.search.domain.services.discovery_resolvers import (
    RelatedContentResolver,
    SimilarContentResolver,
)
from core.uuid7 import uuid7


def _candidate(
    *,
    title: str,
    shared_technology_count: int,
    is_featured: bool = False,
    updated_at: datetime | None = None,
) -> DiscoveryCandidate:
    return DiscoveryCandidate(
        id=uuid7(),
        content_type=SearchContentType.PROJECT,
        title=title,
        slug=title.lower().replace(" ", "-"),
        cover_media_id=None,
        shared_technology_count=shared_technology_count,
        is_featured=is_featured,
        updated_at=updated_at or datetime(2026, 1, 1, tzinfo=UTC),
    )


def test_related_content_resolver_prefers_manual_relationships() -> None:
    manual = RelatedContentResult(
        id=uuid7(),
        content_type=SearchContentType.PROJECT,
        title="Manual",
        slug="manual",
        score=999.0,
        cover_media_id=None,
    )
    resolver = RelatedContentResolver()
    results = resolver.resolve(
        manual_results=[manual],
        candidates=[_candidate(title="Similar", shared_technology_count=3)],
        content_type=SearchContentType.PROJECT,
        limit=5,
        reference_time=datetime(2026, 6, 1, tzinfo=UTC),
    )

    assert len(results) == 1
    assert results[0].title == "Manual"


def test_similar_content_resolver_ranks_by_technology_overlap() -> None:
    resolver = SimilarContentResolver()
    results = resolver.score_candidates(
        content_type=SearchContentType.PROJECT,
        candidates=[
            _candidate(title="Low Overlap", shared_technology_count=1),
            _candidate(title="High Overlap", shared_technology_count=3),
        ],
        limit=5,
        reference_time=datetime(2026, 6, 1, tzinfo=UTC),
    )

    assert results[0].title == "High Overlap"
    assert results[0].score > results[1].score


def test_similar_content_resolver_applies_featured_boost() -> None:
    resolver = SimilarContentResolver()
    reference = datetime(2026, 6, 1, tzinfo=UTC)
    results = resolver.score_candidates(
        content_type=SearchContentType.PROJECT,
        candidates=[
            _candidate(
                title="Regular",
                shared_technology_count=2,
                is_featured=False,
                updated_at=reference,
            ),
            _candidate(
                title="Featured",
                shared_technology_count=2,
                is_featured=True,
                updated_at=reference,
            ),
        ],
        limit=5,
        reference_time=reference,
    )

    assert results[0].title == "Featured"


def test_similar_content_resolver_applies_recency_boost() -> None:
    resolver = SimilarContentResolver()
    reference = datetime(2026, 6, 1, tzinfo=UTC)
    results = resolver.score_candidates(
        content_type=SearchContentType.PROJECT,
        candidates=[
            _candidate(
                title="Older",
                shared_technology_count=2,
                updated_at=datetime(2025, 1, 1, tzinfo=UTC),
            ),
            _candidate(
                title="Recent",
                shared_technology_count=2,
                updated_at=datetime(2026, 5, 20, tzinfo=UTC),
            ),
        ],
        limit=5,
        reference_time=reference,
    )

    assert results[0].title == "Recent"


def test_similar_content_resolver_excludes_zero_overlap_candidates() -> None:
    resolver = SimilarContentResolver()
    results = resolver.score_candidates(
        content_type=SearchContentType.PROJECT,
        candidates=[_candidate(title="No Overlap", shared_technology_count=0)],
        limit=5,
        reference_time=datetime(2026, 6, 1, tzinfo=UTC),
    )

    assert results == []


def test_related_content_resolver_deduplicates_manual_results() -> None:
    shared_id = uuid7()
    manual = [
        RelatedContentResult(
            id=shared_id,
            content_type=SearchContentType.PROJECT,
            title="First",
            slug="first",
            score=999.0,
            cover_media_id=None,
        ),
        RelatedContentResult(
            id=shared_id,
            content_type=SearchContentType.PROJECT,
            title="Duplicate",
            slug="duplicate",
            score=998.0,
            cover_media_id=None,
        ),
    ]
    resolver = RelatedContentResolver()
    results = resolver.resolve(
        manual_results=manual,
        candidates=[],
        content_type=SearchContentType.PROJECT,
        limit=5,
        reference_time=datetime(2026, 6, 1, tzinfo=UTC),
    )

    assert len(results) == 1
