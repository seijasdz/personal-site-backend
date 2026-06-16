from datetime import datetime

from modules.search.domain.constants import (
    FEATURED_BOOST,
    RECENCY_BOOST_MODERATE,
    RECENCY_BOOST_RECENT,
    RECENCY_MODERATE_DAYS,
    RECENCY_RECENT_DAYS,
    TECHNOLOGY_OVERLAP_WEIGHT,
)
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.discovery_candidate import DiscoveryCandidate
from modules.search.domain.read_models.related_content_result import (
    RelatedContentResult,
)


class SimilarContentResolver:
    def score_candidates(
        self,
        *,
        content_type: SearchContentType,
        candidates: list[DiscoveryCandidate],
        limit: int,
        reference_time: datetime,
    ) -> list[RelatedContentResult]:
        scored = [
            RelatedContentResult(
                id=candidate.id,
                content_type=content_type,
                title=candidate.title,
                slug=candidate.slug,
                score=_score_candidate(candidate, reference_time=reference_time),
                cover_media_id=candidate.cover_media_id,
            )
            for candidate in candidates
            if candidate.shared_technology_count > 0
        ]
        scored.sort(key=lambda item: (-item.score, item.title))
        return _deduplicate_results(scored)[:limit]


class RelatedContentResolver:
    def __init__(
        self,
        similar_content_resolver: SimilarContentResolver | None = None,
    ) -> None:
        self._similar_content_resolver = (
            similar_content_resolver or SimilarContentResolver()
        )

    def resolve(
        self,
        *,
        manual_results: list[RelatedContentResult],
        candidates: list[DiscoveryCandidate],
        content_type: SearchContentType,
        limit: int,
        reference_time: datetime,
    ) -> list[RelatedContentResult]:
        if manual_results:
            return _deduplicate_results(manual_results)[:limit]

        return self._similar_content_resolver.score_candidates(
            content_type=content_type,
            candidates=candidates,
            limit=limit,
            reference_time=reference_time,
        )


def _score_candidate(
    candidate: DiscoveryCandidate,
    *,
    reference_time: datetime,
) -> float:
    score = candidate.shared_technology_count * TECHNOLOGY_OVERLAP_WEIGHT
    if candidate.is_featured:
        score += FEATURED_BOOST
    score += _recency_boost(candidate.updated_at, reference_time=reference_time)
    return score


def _recency_boost(updated_at: datetime, *, reference_time: datetime) -> float:
    age_days = max((reference_time - updated_at).days, 0)
    if age_days <= RECENCY_RECENT_DAYS:
        return RECENCY_BOOST_RECENT
    if age_days <= RECENCY_MODERATE_DAYS:
        return RECENCY_BOOST_MODERATE
    return 0.0


def _deduplicate_results(
    results: list[RelatedContentResult],
) -> list[RelatedContentResult]:
    seen: set = set()
    unique: list[RelatedContentResult] = []
    for result in results:
        if result.id in seen:
            continue
        seen.add(result.id)
        unique.append(result)
    return unique
