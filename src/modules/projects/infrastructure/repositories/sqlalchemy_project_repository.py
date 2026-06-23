from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.projects.domain.entities.project import Project
from modules.projects.domain.exceptions.project_errors import (
    DuplicateProjectSlugError,
    InvalidProjectError,
)
from modules.projects.domain.repositories.project_repository import ProjectRepository
from modules.projects.infrastructure.database.project_join_models import (
    ProjectGalleryMediaModel,
    ProjectRelatedProjectModel,
    ProjectTechnologyModel,
)
from modules.projects.infrastructure.database.project_model import ProjectModel
from modules.projects.infrastructure.mappers.project_mapper import ProjectMapper


class SqlAlchemyProjectRepository(ProjectRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, project_id: UUID) -> Project | None:
        statement = select(ProjectModel).where(
            ProjectModel.id == project_id,
            ProjectModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return await self._to_domain(model)

    async def get_by_slug(self, slug: str) -> Project | None:
        statement = select(ProjectModel).where(
            ProjectModel.slug == slug,
            ProjectModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return await self._to_domain(model)

    async def exists(self, project_id: UUID) -> bool:
        statement = select(func.count()).select_from(ProjectModel).where(
            ProjectModel.id == project_id,
            ProjectModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        return int(result.scalar_one()) > 0

    async def list_projects(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[Project]:
        count_statement = (
            select(func.count())
            .select_from(ProjectModel)
            .where(ProjectModel.deleted_at.is_(None))
        )
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(ProjectModel)
            .where(ProjectModel.deleted_at.is_(None))
            .order_by(ProjectModel.created_at.desc(), ProjectModel.title.asc())
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        models = result.scalars().all()

        items: list[Project] = []
        for model in models:
            items.append(await self._to_domain(model))

        return PaginatedResult(
            items=items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def save(self, project: Project) -> None:
        try:
            model = await self._session.get(ProjectModel, project.id)
            if model is None:
                self._session.add(ProjectMapper.to_model(project))
            else:
                ProjectMapper.update_model(model, project)
            await self._session.flush()

            await self._session.execute(
                delete(ProjectTechnologyModel).where(
                    ProjectTechnologyModel.project_id == project.id
                )
            )
            await self._session.execute(
                delete(ProjectRelatedProjectModel).where(
                    ProjectRelatedProjectModel.project_id == project.id
                )
            )
            await self._session.execute(
                delete(ProjectGalleryMediaModel).where(
                    ProjectGalleryMediaModel.project_id == project.id
                )
            )
            for technology_model in ProjectMapper.to_technology_models(project):
                self._session.add(technology_model)
            for related_model in ProjectMapper.to_related_project_models(project):
                self._session.add(related_model)
            for gallery_model in ProjectMapper.to_gallery_media_models(project):
                self._session.add(gallery_model)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error

    async def _to_domain(self, model: ProjectModel) -> Project:
        technology_models = await self._load_technology_models(model.id)
        related_project_models = await self._load_related_project_models(model.id)
        gallery_media_models = await self._load_gallery_media_models(model.id)
        return ProjectMapper.to_domain(
            model,
            technology_models=technology_models,
            related_project_models=related_project_models,
            gallery_media_models=gallery_media_models,
        )

    async def _load_technology_models(
        self,
        project_id: UUID,
    ) -> list[ProjectTechnologyModel]:
        statement = select(ProjectTechnologyModel).where(
            ProjectTechnologyModel.project_id == project_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def _load_related_project_models(
        self,
        project_id: UUID,
    ) -> list[ProjectRelatedProjectModel]:
        statement = select(ProjectRelatedProjectModel).where(
            ProjectRelatedProjectModel.project_id == project_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def _load_gallery_media_models(
        self,
        project_id: UUID,
    ) -> list[ProjectGalleryMediaModel]:
        statement = select(ProjectGalleryMediaModel).where(
            ProjectGalleryMediaModel.project_id == project_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "projects_slug" in message or "slug" in message:
        return DuplicateProjectSlugError("Project with the same slug already exists.")
    return InvalidProjectError("Project violates a database constraint.")
