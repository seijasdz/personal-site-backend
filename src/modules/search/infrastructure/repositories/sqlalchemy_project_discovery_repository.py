from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.projects.infrastructure.database.project_join_models import (
    ProjectRelatedProjectModel,
    ProjectTechnologyModel,
)
from modules.projects.infrastructure.database.project_model import ProjectModel
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.discovery_candidate import DiscoveryCandidate
from modules.search.domain.read_models.related_content_result import (
    RelatedContentResult,
)
from modules.search.domain.repositories.discovery_repositories import (
    ProjectDiscoveryRepository,
)
from modules.search.infrastructure.repositories.discovery_mapping import (
    manual_related_result,
    map_candidate_row,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyProjectDiscoveryRepository(ProjectDiscoveryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_manual_related_projects(
        self,
        project_id,
        *,
        limit: int,
    ) -> list[RelatedContentResult]:
        statement = (
            select(
                ProjectModel.id,
                ProjectModel.title,
                ProjectModel.slug,
                ProjectModel.cover_media_id,
                ProjectRelatedProjectModel.display_order,
            )
            .join(
                ProjectRelatedProjectModel,
                ProjectRelatedProjectModel.related_project_id == ProjectModel.id,
            )
            .where(
                ProjectRelatedProjectModel.project_id == project_id,
                ProjectModel.publication_status == PublicationStatus.PUBLISHED,
                ProjectModel.deleted_at.is_(None),
            )
            .order_by(ProjectRelatedProjectModel.display_order.asc())
            .limit(limit)
        )
        rows = (await self._session.execute(statement)).all()
        return [
            manual_related_result(
                content_type=SearchContentType.PROJECT,
                item_id=row.id,
                title=row.title,
                slug=row.slug,
                cover_media_id=row.cover_media_id,
                display_order=row.display_order,
            )
            for row in rows
        ]

    async def get_similar_project_candidates(
        self,
        project_id,
        *,
        limit: int,
    ) -> list[DiscoveryCandidate]:
        source_technologies = (
            select(ProjectTechnologyModel.technology_id)
            .where(ProjectTechnologyModel.project_id == project_id)
            .subquery()
        )
        overlap_count = func.count(ProjectTechnologyModel.technology_id).label(
            "shared_technology_count"
        )
        statement = (
            select(
                ProjectModel.id,
                ProjectModel.title,
                ProjectModel.slug,
                ProjectModel.cover_media_id,
                ProjectModel.is_featured,
                ProjectModel.updated_at,
                overlap_count,
            )
            .join(
                ProjectTechnologyModel,
                ProjectTechnologyModel.project_id == ProjectModel.id,
            )
            .where(
                ProjectModel.id != project_id,
                ProjectModel.publication_status == PublicationStatus.PUBLISHED,
                ProjectModel.deleted_at.is_(None),
                ProjectTechnologyModel.technology_id.in_(select(source_technologies)),
            )
            .group_by(
                ProjectModel.id,
                ProjectModel.title,
                ProjectModel.slug,
                ProjectModel.cover_media_id,
                ProjectModel.is_featured,
                ProjectModel.updated_at,
            )
            .order_by(overlap_count.desc(), ProjectModel.updated_at.desc())
            .limit(limit)
        )
        rows = (await self._session.execute(statement)).all()
        return [
            map_candidate_row(row, content_type=SearchContentType.PROJECT)
            for row in rows
        ]
