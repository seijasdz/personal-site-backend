from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.ai.infrastructure.database.ai_showcase_models import (
    AiShowcaseEntryModel,
    AiShowcaseEntryTechnologyModel,
    AiShowcaseRelatedEntryModel,
)
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.discovery_candidate import DiscoveryCandidate
from modules.search.domain.read_models.related_content_result import (
    RelatedContentResult,
)
from modules.search.domain.repositories.discovery_repositories import (
    AiShowcaseDiscoveryRepository,
)
from modules.search.infrastructure.repositories.discovery_mapping import (
    manual_related_result,
    map_candidate_row,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyAiShowcaseDiscoveryRepository(AiShowcaseDiscoveryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_manual_related_entries(
        self,
        ai_showcase_entry_id,
        *,
        limit: int,
    ) -> list[RelatedContentResult]:
        statement = (
            select(
                AiShowcaseEntryModel.id,
                AiShowcaseEntryModel.title,
                AiShowcaseEntryModel.slug,
                AiShowcaseEntryModel.cover_media_id,
                AiShowcaseRelatedEntryModel.display_order,
            )
            .join(
                AiShowcaseRelatedEntryModel,
                AiShowcaseRelatedEntryModel.related_entry_id == AiShowcaseEntryModel.id,
            )
            .where(
                AiShowcaseRelatedEntryModel.ai_showcase_entry_id
                == ai_showcase_entry_id,
                AiShowcaseEntryModel.publication_status == PublicationStatus.PUBLISHED,
                AiShowcaseEntryModel.deleted_at.is_(None),
            )
            .order_by(AiShowcaseRelatedEntryModel.display_order.asc())
            .limit(limit)
        )
        rows = (await self._session.execute(statement)).all()
        return [
            manual_related_result(
                content_type=SearchContentType.AI_SHOWCASE,
                item_id=row.id,
                title=row.title,
                slug=row.slug,
                cover_media_id=row.cover_media_id,
                display_order=row.display_order,
            )
            for row in rows
        ]

    async def get_similar_entry_candidates(
        self,
        ai_showcase_entry_id,
        *,
        limit: int,
    ) -> list[DiscoveryCandidate]:
        source_technologies = (
            select(AiShowcaseEntryTechnologyModel.technology_id)
            .where(
                AiShowcaseEntryTechnologyModel.ai_showcase_entry_id
                == ai_showcase_entry_id
            )
            .subquery()
        )
        overlap_count = func.count(AiShowcaseEntryTechnologyModel.technology_id).label(
            "shared_technology_count"
        )
        statement = (
            select(
                AiShowcaseEntryModel.id,
                AiShowcaseEntryModel.title,
                AiShowcaseEntryModel.slug,
                AiShowcaseEntryModel.cover_media_id,
                AiShowcaseEntryModel.is_featured,
                AiShowcaseEntryModel.updated_at,
                overlap_count,
            )
            .join(
                AiShowcaseEntryTechnologyModel,
                AiShowcaseEntryTechnologyModel.ai_showcase_entry_id
                == AiShowcaseEntryModel.id,
            )
            .where(
                AiShowcaseEntryModel.id != ai_showcase_entry_id,
                AiShowcaseEntryModel.publication_status == PublicationStatus.PUBLISHED,
                AiShowcaseEntryModel.deleted_at.is_(None),
                AiShowcaseEntryTechnologyModel.technology_id.in_(
                    select(source_technologies)
                ),
            )
            .group_by(
                AiShowcaseEntryModel.id,
                AiShowcaseEntryModel.title,
                AiShowcaseEntryModel.slug,
                AiShowcaseEntryModel.cover_media_id,
                AiShowcaseEntryModel.is_featured,
                AiShowcaseEntryModel.updated_at,
            )
            .order_by(overlap_count.desc(), AiShowcaseEntryModel.updated_at.desc())
            .limit(limit)
        )
        rows = (await self._session.execute(statement)).all()
        return [
            map_candidate_row(row, content_type=SearchContentType.AI_SHOWCASE)
            for row in rows
        ]
