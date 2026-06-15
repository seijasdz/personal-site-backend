from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.services.application.use_cases.create_service_use_case import (
    CreateServiceUseCase,
    RepositoryFactory,
)
from modules.services.application.use_cases.delete_service_use_case import (
    DeleteServiceUseCase,
)
from modules.services.application.use_cases.service_query_use_cases import (
    GetServiceUseCase,
    ListServicesUseCase,
)
from modules.services.application.use_cases.update_service_use_case import (
    UpdateServiceUseCase,
)
from modules.services.domain.repositories.service_repository import ServiceRepository
from modules.services.infrastructure.repositories.sqlalchemy_service_repository import (  # noqa: E501
    SqlAlchemyServiceRepository,
)


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return create_session_factory()


def build_service_repository(session: AsyncSession) -> ServiceRepository:
    return SqlAlchemyServiceRepository(session)


def _service_repository_factory() -> RepositoryFactory:
    return cast(RepositoryFactory, build_service_repository)


def build_create_service_use_case() -> CreateServiceUseCase:
    session_factory = get_session_factory()
    return CreateServiceUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_service_repository_factory(),
    )


def build_update_service_use_case() -> UpdateServiceUseCase:
    session_factory = get_session_factory()
    return UpdateServiceUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_service_repository_factory(),
    )


def build_delete_service_use_case() -> DeleteServiceUseCase:
    session_factory = get_session_factory()
    return DeleteServiceUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_service_repository_factory(),
    )


def build_get_service_use_case() -> GetServiceUseCase:
    session_factory = get_session_factory()
    return GetServiceUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_service_repository_factory(),
    )


def build_list_services_use_case() -> ListServicesUseCase:
    session_factory = get_session_factory()
    return ListServicesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_service_repository_factory(),
    )
