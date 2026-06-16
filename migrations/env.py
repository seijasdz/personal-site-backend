import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from core.config import load_settings

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

from infra.database.base import Base  # noqa: E402

# Import ORM models so Alembic metadata includes identity tables.
from modules.auth.infrastructure.database.session_model import (  # noqa: E402
    SessionModel,  # noqa: F401
)
from modules.auth.infrastructure.database.user_model import UserModel  # noqa: E402, F401
from modules.blog.infrastructure.database.blog_category_model import (  # noqa: E402
    BlogCategoryModel,  # noqa: F401
)
from modules.blog.infrastructure.database.blog_join_models import (  # noqa: E402
    BlogPostRelatedPostModel,  # noqa: F401
    BlogPostTagModel,  # noqa: F401
    BlogPostTechnologyModel,  # noqa: F401
)
from modules.blog.infrastructure.database.blog_post_model import (  # noqa: E402
    BlogPostModel,  # noqa: F401
)
from modules.blog.infrastructure.database.blog_tag_model import (  # noqa: E402
    BlogTagModel,  # noqa: F401
)
from modules.ai.infrastructure.database.ai_showcase_models import (  # noqa: E402
    AiShowcaseEntryModel,  # noqa: F401
    AiShowcaseEntryTechnologyModel,  # noqa: F401
    AiShowcaseRelatedEntryModel,  # noqa: F401
)
from modules.architecture.infrastructure.database.architecture_models import (  # noqa: E402
    ArchitectureEntryModel,  # noqa: F401
    ArchitectureEntryTechnologyModel,  # noqa: F401
    ArchitectureRelatedEntryModel,  # noqa: F401
)
from modules.certifications.infrastructure.database.certification_model import (  # noqa: E402
    CertificationModel,  # noqa: F401
)
from modules.certifications.infrastructure.database.certification_technology_model import (  # noqa: E402
    CertificationTechnologyModel,  # noqa: F401
)
from modules.configuration.infrastructure.database.configuration_models import (  # noqa: E402
    HomeConfigModel,  # noqa: F401
    SiteSettingsModel,  # noqa: F401
)
from modules.projects.infrastructure.database.project_join_models import (  # noqa: E402
    ProjectRelatedProjectModel,  # noqa: F401
    ProjectTechnologyModel,  # noqa: F401
)
from modules.projects.infrastructure.database.project_model import (  # noqa: E402
    ProjectModel,  # noqa: F401
)
from modules.media.infrastructure.database.media_asset_model import (  # noqa: E402
    MediaAssetModel,  # noqa: F401
)
from modules.experience.infrastructure.database.experience_entry_model import (  # noqa: E402
    ExperienceEntryModel,  # noqa: F401
)
from modules.experience.infrastructure.database.experience_entry_technology_model import (  # noqa: E402
    ExperienceEntryTechnologyModel,  # noqa: F401
)
from modules.services.infrastructure.database.service_model import (  # noqa: E402
    ServiceModel,  # noqa: F401
)
from modules.technologies.infrastructure.database.technology_model import (  # noqa: E402
    TechnologyModel,  # noqa: F401
)

target_metadata = Base.metadata


def get_database_url() -> str:
    return load_settings().database_url.get_secret_value()


def run_migrations_offline() -> None:
    context.configure(
        url=get_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    configuration = config.get_section(config.config_ini_section) or {}
    configuration["sqlalchemy.url"] = get_database_url()
    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
