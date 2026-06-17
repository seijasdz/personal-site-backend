from datetime import UTC, datetime
from uuid import uuid4

import pytest

from tests.unit.configuration.conftest import SiteSettingsFactory
from tests.unit.configuration.home_config_factory import HomeConfigFactory

from core.security.clock import Clock
from modules.configuration.application.commands.configuration_commands import (
    UpdateHomeConfigCommand,
    UpdateSiteSettingsCommand,
)
from modules.configuration.application.exceptions.configuration_application_errors import (
    HomeConfigNotFoundError,
    InvalidHomeConfigOperationError,
    InvalidSiteSettingsOperationError,
    MediaReferenceNotFoundError,
    SiteSettingsNotFoundError,
)
from modules.configuration.application.queries.configuration_queries import (
    GetHomeConfigQuery,
    GetSiteSettingsQuery,
)
from modules.configuration.application.use_cases.get_home_config_use_case import (
    GetHomeConfigUseCase,
)
from modules.configuration.application.use_cases.get_site_settings_use_case import (
    GetSiteSettingsUseCase,
)
from modules.configuration.application.use_cases.update_home_config_use_case import (
    UpdateHomeConfigUseCase,
)
from modules.configuration.application.use_cases.update_site_settings_use_case import (
    UpdateSiteSettingsUseCase,
)
from modules.configuration.domain.entities.home_config import HomeConfig
from modules.configuration.domain.entities.site_settings import SiteSettings
from shared.value_objects.call_to_action import CallToAction
from shared.value_objects.owner_links import OwnerLinks
from shared.value_objects.seo_meta import SeoMeta


class FixedClock(Clock):
    def __init__(self, fixed_time: datetime) -> None:
        self._fixed_time = fixed_time

    def now(self) -> datetime:
        return self._fixed_time


class FakeUnitOfWork:
    def __init__(self, session: object) -> None:
        self.session = session

    async def __aenter__(self) -> "FakeUnitOfWork":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        return None

    async def commit(self) -> None:
        return None


class FakeSiteSettingsRepository:
    def __init__(self) -> None:
        self.saved: SiteSettings | None = None

    async def get(self) -> SiteSettings | None:
        return self.saved

    async def save(self, site_settings: SiteSettings) -> None:
        self.saved = site_settings


class FakeHomeConfigRepository:
    def __init__(self) -> None:
        self.saved: HomeConfig | None = None

    async def get(self) -> HomeConfig | None:
        return self.saved

    async def save(self, home_config: HomeConfig) -> None:
        self.saved = home_config


class FakeMediaAssetExistencePort:
    def __init__(self, *, exists: bool = True) -> None:
        self._exists = exists

    async def exists(self, media_asset_id) -> bool:
        _ = media_asset_id
        return self._exists


class FakeMediaPublicationPort:
    def __init__(self) -> None:
        self.published_media_ids: list = []

    async def publish_referenced_media_in_session(
        self,
        session: object,
        media_id,
    ) -> None:
        _ = session
        if media_id is not None:
            self.published_media_ids.append(media_id)


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(datetime(2026, 1, 1, tzinfo=UTC))


@pytest.mark.asyncio
async def test_get_site_settings_raises_not_found() -> None:
    repository = FakeSiteSettingsRepository()
    use_case = GetSiteSettingsUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
    )

    with pytest.raises(SiteSettingsNotFoundError):
        await use_case.execute(GetSiteSettingsQuery())


@pytest.mark.asyncio
async def test_update_site_settings_creates_singleton(fixed_clock: FixedClock) -> None:
    repository = FakeSiteSettingsRepository()
    use_case = UpdateSiteSettingsUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        UpdateSiteSettingsCommand(
            site_name="CMD Portfolio",
            site_description="Description",
            site_url="https://example.com",
            logo_media_id=None,
            site_owner_media_id=None,
            owner_links=OwnerLinks(),
            default_seo=SeoMeta(title="SEO"),
        )
    )

    assert repository.saved is not None
    assert result.site_name == "CMD Portfolio"


@pytest.mark.asyncio
async def test_update_site_settings_publishes_referenced_media(
    fixed_clock: FixedClock,
) -> None:
    repository = FakeSiteSettingsRepository()
    media_publication_port = FakeMediaPublicationPort()
    logo_media_id = uuid4()
    owner_media_id = uuid4()
    use_case = UpdateSiteSettingsUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        media_publication_port=media_publication_port,
        clock=fixed_clock,
    )

    await use_case.execute(
        UpdateSiteSettingsCommand(
            site_name="CMD Portfolio",
            site_description="Description",
            site_url="https://example.com",
            logo_media_id=logo_media_id,
            site_owner_media_id=owner_media_id,
            owner_links=OwnerLinks(),
            default_seo=SeoMeta(title="SEO"),
        )
    )

    assert media_publication_port.published_media_ids == [
        logo_media_id,
        owner_media_id,
    ]


@pytest.mark.asyncio
async def test_update_site_settings_rejects_missing_media(fixed_clock: FixedClock) -> None:
    repository = FakeSiteSettingsRepository()
    use_case = UpdateSiteSettingsUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
        media_asset_existence_port=FakeMediaAssetExistencePort(exists=False),
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    with pytest.raises(MediaReferenceNotFoundError):
        await use_case.execute(
            UpdateSiteSettingsCommand(
                site_name="CMD Portfolio",
                site_description="Description",
                site_url="https://example.com",
                logo_media_id=uuid4(),
                site_owner_media_id=None,
                owner_links=OwnerLinks(),
                default_seo=SeoMeta(title="SEO"),
            )
        )


@pytest.mark.asyncio
async def test_update_site_settings_maps_domain_validation(
    fixed_clock: FixedClock,
) -> None:
    repository = FakeSiteSettingsRepository()
    use_case = UpdateSiteSettingsUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    with pytest.raises(InvalidSiteSettingsOperationError, match="site_name"):
        await use_case.execute(
            UpdateSiteSettingsCommand(
                site_name="   ",
                site_description="Description",
                site_url="https://example.com",
                logo_media_id=None,
                site_owner_media_id=None,
                owner_links=OwnerLinks(),
                default_seo=SeoMeta(title="SEO"),
            )
        )


@pytest.mark.asyncio
async def test_get_home_config_raises_not_found() -> None:
    repository = FakeHomeConfigRepository()
    use_case = GetHomeConfigUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
    )

    with pytest.raises(HomeConfigNotFoundError):
        await use_case.execute(GetHomeConfigQuery())


@pytest.mark.asyncio
async def test_update_home_config_creates_singleton(fixed_clock: FixedClock) -> None:
    repository = FakeHomeConfigRepository()
    use_case = UpdateHomeConfigUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
        clock=fixed_clock,
    )

    result = await use_case.execute(
        UpdateHomeConfigCommand(
            hero_title="Hero",
            hero_subtitle="Subtitle",
            hero_primary_cta=CallToAction(
                label="View Projects",
                url="/projects",
                target="_self",
            ),
            hero_secondary_cta=CallToAction(
                label="Contact Me",
                url="/contact",
                target="_self",
            ),
            featured_projects_limit=3,
            featured_posts_limit=5,
        )
    )

    assert repository.saved is not None
    assert result.hero_title == "Hero"


@pytest.mark.asyncio
async def test_update_home_config_maps_domain_validation(
    fixed_clock: FixedClock,
) -> None:
    repository = FakeHomeConfigRepository()
    use_case = UpdateHomeConfigUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
        clock=fixed_clock,
    )

    with pytest.raises(InvalidHomeConfigOperationError, match="featured_posts_limit"):
        await use_case.execute(
            UpdateHomeConfigCommand(
                hero_title="Hero",
                hero_subtitle="Subtitle",
                hero_primary_cta=CallToAction(
                    label="View Projects",
                    url="/projects",
                    target="_self",
                ),
                hero_secondary_cta=CallToAction(
                    label="Contact Me",
                    url="/contact",
                    target="_self",
                ),
                featured_projects_limit=3,
                featured_posts_limit=-1,
            )
        )


@pytest.mark.asyncio
async def test_get_site_settings_returns_existing() -> None:
    repository = FakeSiteSettingsRepository()
    repository.saved = SiteSettingsFactory.existing()
    use_case = GetSiteSettingsUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=lambda _session: repository,
    )

    result = await use_case.execute(GetSiteSettingsQuery())

    assert result.site_name == "CMD Portfolio"
