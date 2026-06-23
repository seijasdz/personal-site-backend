from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.projects.domain.read_models.public_project_read_models import (
    PublicProjectDetailReadModel,
    PublicProjectLinkReadModel,
    PublicProjectListFilters,
    PublicProjectListItemReadModel,
    PublicProjectMetricReadModel,
    PublicProjectTechnologyReadModel,
)
from modules.projects.domain.repositories.public_project_read_repository import (
    PublicProjectReadRepository,
)
from modules.projects.infrastructure.database.project_join_models import (
    ProjectGalleryMediaModel,
    ProjectTechnologyModel,
)
from modules.projects.infrastructure.database.project_model import ProjectModel
from modules.projects.infrastructure.repositories.public_project_read_mapping import (
    map_detail_model,
    map_list_item_model,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyPublicProjectReadRepository(PublicProjectReadRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_published_by_slug(
        self,
        slug: str,
    ) -> PublicProjectDetailReadModel | None:
        statement = select(ProjectModel).where(
            ProjectModel.slug == slug,
            ProjectModel.publication_status == PublicationStatus.PUBLISHED,
            ProjectModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None

        technology_models = await self._load_technology_models(model.id)
        gallery_media_models = await self._load_gallery_media_models(model.id)
        return map_detail_model(
            model,
            technology_models=technology_models,
            gallery_media_models=gallery_media_models,
        )

    async def list_published(
        self,
        page_request: PageRequest,
        filters: PublicProjectListFilters,
    ) -> PaginatedResult[PublicProjectListItemReadModel]:
        conditions = [
            ProjectModel.publication_status == PublicationStatus.PUBLISHED,
            ProjectModel.deleted_at.is_(None),
        ]
        if filters.featured is not None:
            conditions.append(ProjectModel.is_featured == filters.featured)
        if filters.project_type is not None:
            conditions.append(ProjectModel.project_type == filters.project_type)

        count_statement = (
            select(func.count()).select_from(ProjectModel).where(*conditions)
        )
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(ProjectModel)
            .where(*conditions)
            .order_by(ProjectModel.created_at.desc(), ProjectModel.title.asc())
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        models = result.scalars().all()

        return PaginatedResult(
            items=[map_list_item_model(model) for model in models],
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def _load_technology_models(
        self,
        project_id,
    ) -> list[ProjectTechnologyModel]:
        statement = (
            select(ProjectTechnologyModel)
            .where(ProjectTechnologyModel.project_id == project_id)
            .order_by(ProjectTechnologyModel.display_order.asc())
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def _load_gallery_media_models(
        self,
        project_id,
    ) -> list[ProjectGalleryMediaModel]:
        statement = (
            select(ProjectGalleryMediaModel)
            .where(ProjectGalleryMediaModel.project_id == project_id)
            .order_by(ProjectGalleryMediaModel.display_order.asc())
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())
