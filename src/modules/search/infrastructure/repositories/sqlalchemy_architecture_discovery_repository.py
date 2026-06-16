from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.architecture.infrastructure.database.architecture_models import (
    ArchitectureEntryModel,
    ArchitectureEntryTechnologyModel,
    ArchitectureRelatedEntryModel,
)
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.discovery_candidate import DiscoveryCandidate
from modules.search.domain.read_models.related_content_result import (
    RelatedContentResult,
)
from modules.search.domain.repositories.discovery_repositories import (
    ArchitectureDiscoveryRepository,
)
from modules.search.infrastructure.repositories.discovery_mapping import (
    manual_related_result,
    map_candidate_row,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyArchitectureDiscoveryRepository(ArchitectureDiscoveryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_manual_related_entries(
        self,
        architecture_entry_id,
        *,
        limit: int,
    ) -> list[RelatedContentResult]:
        statement = (
            select(
                ArchitectureEntryModel.id,
                ArchitectureEntryModel.title,
                ArchitectureEntryModel.slug,
                ArchitectureEntryModel.cover_media_id,
                ArchitectureRelatedEntryModel.display_order,
            )
            .join(
                ArchitectureRelatedEntryModel,
                ArchitectureRelatedEntryModel.related_entry_id
                == ArchitectureEntryModel.id,
            )
            .where(
                ArchitectureRelatedEntryModel.architecture_entry_id
                == architecture_entry_id,
                ArchitectureEntryModel.publication_status
                == PublicationStatus.PUBLISHED,
                ArchitectureEntryModel.deleted_at.is_(None),
            )
            .order_by(ArchitectureRelatedEntryModel.display_order.asc())
            .limit(limit)
        )
        rows = (await self._session.execute(statement)).all()
        return [
            manual_related_result(
                content_type=SearchContentType.ARCHITECTURE,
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
        architecture_entry_id,
        *,
        limit: int,
    ) -> list[DiscoveryCandidate]:
        source_technologies = (
            select(ArchitectureEntryTechnologyModel.technology_id)
            .where(
                ArchitectureEntryTechnologyModel.architecture_entry_id
                == architecture_entry_id
            )
            .subquery()
        )
        overlap_count = func.count(
            ArchitectureEntryTechnologyModel.technology_id
        ).label("shared_technology_count")
        statement = (
            select(
                ArchitectureEntryModel.id,
                ArchitectureEntryModel.title,
                ArchitectureEntryModel.slug,
                ArchitectureEntryModel.cover_media_id,
                ArchitectureEntryModel.is_featured,
                ArchitectureEntryModel.updated_at,
                overlap_count,
            )
            .join(
                ArchitectureEntryTechnologyModel,
                ArchitectureEntryTechnologyModel.architecture_entry_id
                == ArchitectureEntryModel.id,
            )
            .where(
                ArchitectureEntryModel.id != architecture_entry_id,
                ArchitectureEntryModel.publication_status
                == PublicationStatus.PUBLISHED,
                ArchitectureEntryModel.deleted_at.is_(None),
                ArchitectureEntryTechnologyModel.technology_id.in_(
                    select(source_technologies)
                ),
            )
            .group_by(
                ArchitectureEntryModel.id,
                ArchitectureEntryModel.title,
                ArchitectureEntryModel.slug,
                ArchitectureEntryModel.cover_media_id,
                ArchitectureEntryModel.is_featured,
                ArchitectureEntryModel.updated_at,
            )
            .order_by(overlap_count.desc(), ArchitectureEntryModel.updated_at.desc())
            .limit(limit)
        )
        rows = (await self._session.execute(statement)).all()
        return [
            map_candidate_row(row, content_type=SearchContentType.ARCHITECTURE)
            for row in rows
        ]
