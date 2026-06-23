from datetime import UTC, datetime

import pytest
from sqlalchemy import text
from tests.unit.projects.conftest import ProjectFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.projects.domain.exceptions.project_errors import DuplicateProjectSlugError
from modules.projects.domain.value_objects.project_technology_link import (
    ProjectTechnologyLink,
)
from modules.projects.infrastructure.repositories.sqlalchemy_project_repository import (  # noqa: E501
    SqlAlchemyProjectRepository,
)


@pytest.mark.asyncio
async def test_repository_save_and_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    project = ProjectFactory.create(
        id=uuid7(),
        slug="portfolio-platform",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(project)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        loaded = await repository.get_by_id(project.id)

    assert loaded is not None
    assert loaded.slug == "portfolio-platform"


@pytest.mark.asyncio
async def test_repository_get_by_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    project = ProjectFactory.create(
        id=uuid7(),
        slug="searchable-project",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(project)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        loaded = await repository.get_by_slug("searchable-project")

    assert loaded is not None
    assert loaded.id == project.id


@pytest.mark.asyncio
async def test_repository_enforces_unique_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    first = ProjectFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        title="First",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    second = ProjectFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        title="Second",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(first)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        with pytest.raises(DuplicateProjectSlugError):
            await repository.save(second)
            await session.commit()


@pytest.mark.asyncio
async def test_repository_persists_technology_links(db_engine) -> None:
    from uuid import uuid4

    session_factory = create_session_factory(db_engine)
    technology_id = uuid4()
    project = ProjectFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        technologies=[
            ProjectTechnologyLink(technology_id=technology_id, display_order=0)
        ],
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(project)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        loaded = await repository.get_by_id(project.id)

    assert loaded is not None
    assert len(loaded.technologies) == 1


@pytest.mark.asyncio
async def test_repository_persists_gallery_media(db_engine) -> None:
    from uuid import uuid4

    from modules.projects.domain.value_objects.project_gallery_media_link import (
        ProjectGalleryMediaLink,
    )

    session_factory = create_session_factory(db_engine)
    media_id = uuid4()
    project = ProjectFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        gallery_media=[ProjectGalleryMediaLink(media_id=media_id, display_order=1)],
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(project)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        loaded = await repository.get_by_id(project.id)

    assert loaded is not None
    assert len(loaded.gallery_media) == 1
    assert loaded.gallery_media[0].media_id == media_id
    assert loaded.gallery_media[0].display_order == 1


@pytest.mark.asyncio
async def test_repository_soft_delete_excludes_from_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    project = ProjectFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(project)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        loaded = await repository.get_by_id(project.id)
        assert loaded is not None
        loaded.soft_delete(
            at=datetime(2026, 1, 2, tzinfo=UTC),
            deleted_by=loaded.created_by,
        )
        await repository.save(loaded)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        loaded = await repository.get_by_id(project.id)

    assert loaded is None


@pytest.mark.asyncio
async def test_repository_generates_search_vector(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    project = ProjectFactory.create(
        id=uuid7(),
        title="Search Title",
        summary="Search Summary",
        description="Search Description",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(project)
        await session.commit()

    async with session_factory() as session:
        result = await session.execute(
            text(
                "SELECT search_vector IS NOT NULL "
                "FROM projects WHERE id = :project_id"
            ),
            {"project_id": project.id},
        )

    assert result.scalar_one() is True


@pytest.mark.asyncio
async def test_repository_exists_returns_false_for_deleted_project(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    project = ProjectFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        deleted_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        await repository.save(project)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyProjectRepository(session)
        exists = await repository.exists(project.id)

    assert exists is False
