from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.configuration.application.use_cases.get_home_config_use_case import (
    GetHomeConfigUseCase,
)
from modules.configuration.application.use_cases.get_home_config_use_case import (
    RepositoryFactory as HomeConfigRepositoryFactory,
)
from modules.configuration.application.use_cases.get_site_settings_use_case import (
    GetSiteSettingsUseCase,
)
from modules.configuration.application.use_cases.get_site_settings_use_case import (
    RepositoryFactory as SiteSettingsRepositoryFactory,
)
from modules.configuration.application.use_cases.update_home_config_use_case import (
    UpdateHomeConfigUseCase,
)
from modules.configuration.application.use_cases.update_site_settings_use_case import (
    UpdateSiteSettingsUseCase,
)
from modules.configuration.domain.repositories.configuration_repositories import (
    HomeConfigRepository,
    SiteSettingsRepository,
)
from modules.configuration.infrastructure.repositories.sqlalchemy_home_config_repository import (  # noqa: E501
    SqlAlchemyHomeConfigRepository,
)
from modules.configuration.infrastructure.repositories.sqlalchemy_site_settings_repository import (  # noqa: E501
    SqlAlchemySiteSettingsRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)
from modules.media.infrastructure.providers.media_asset_existence_adapter import (
    MediaAssetExistenceAdapter,
)
from modules.media.infrastructure.providers.media_publication_adapter import (
    MediaPublicationAdapter,
)


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return create_session_factory()


@lru_cache
def get_media_asset_existence_port() -> MediaAssetExistencePort:
    return MediaAssetExistenceAdapter(session_factory=get_session_factory())


@lru_cache
def get_media_publication_port() -> MediaPublicationPort:
    return MediaPublicationAdapter()


def build_site_settings_repository(session: AsyncSession) -> SiteSettingsRepository:
    return SqlAlchemySiteSettingsRepository(session)


def build_home_config_repository(session: AsyncSession) -> HomeConfigRepository:
    return SqlAlchemyHomeConfigRepository(session)


def _site_settings_repository_factory() -> SiteSettingsRepositoryFactory:
    return cast(SiteSettingsRepositoryFactory, build_site_settings_repository)


def _home_config_repository_factory() -> HomeConfigRepositoryFactory:
    return cast(HomeConfigRepositoryFactory, build_home_config_repository)


def build_get_site_settings_use_case() -> GetSiteSettingsUseCase:
    session_factory = get_session_factory()
    return GetSiteSettingsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_site_settings_repository_factory(),
    )


def build_update_site_settings_use_case() -> UpdateSiteSettingsUseCase:
    session_factory = get_session_factory()
    return UpdateSiteSettingsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_site_settings_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        media_publication_port=get_media_publication_port(),
    )


def build_get_home_config_use_case() -> GetHomeConfigUseCase:
    session_factory = get_session_factory()
    return GetHomeConfigUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_home_config_repository_factory(),
    )


def build_update_home_config_use_case() -> UpdateHomeConfigUseCase:
    session_factory = get_session_factory()
    return UpdateHomeConfigUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_home_config_repository_factory(),
    )
