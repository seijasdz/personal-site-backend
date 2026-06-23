from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import load_settings
from infra.bootstrap.ai_foundation import bootstrap_ai_foundation
from infra.bootstrap.background_jobs import bootstrap_background_jobs
from infra.bootstrap.observability import (
    bootstrap_observability,
    get_observability_coordinator,
    get_performance_monitor_port,
    is_observability_middleware_enabled,
)
from modules.ai.presentation.exception_handlers import (
    register_ai_showcase_exception_handlers,
)
from modules.ai.presentation.public.routers.public_ai_showcase_router import (
    router as public_ai_showcase_router,
)
from modules.ai.presentation.routers.admin_ai_showcase_router import (
    router as admin_ai_showcase_router,
)
from modules.architecture.presentation.exception_handlers import (
    register_architecture_exception_handlers,
)
from modules.architecture.presentation.public.routers.public_architecture_router import (  # noqa: E501
    router as public_architecture_router,
)
from modules.architecture.presentation.routers.admin_architecture_router import (
    router as admin_architecture_router,
)
from modules.auth.presentation.exception_handlers import (
    register_auth_exception_handlers,
)
from modules.auth.presentation.routers.auth_router import router as auth_router
from modules.blog.presentation.exception_handlers import (
    register_blog_exception_handlers,
)
from modules.blog.presentation.public.routers.public_blog_post_router import (
    router as public_blog_post_router,
)
from modules.blog.presentation.routers.admin_blog_category_router import (
    router as admin_blog_category_router,
)
from modules.blog.presentation.routers.admin_blog_post_router import (
    router as admin_blog_post_router,
)
from modules.blog.presentation.routers.admin_blog_tag_router import (
    router as admin_blog_tag_router,
)
from modules.certifications.presentation.exception_handlers import (
    register_certification_exception_handlers,
)
from modules.certifications.presentation.public.routers.public_certification_router import (  # noqa: E501
    router as public_certification_router,
)
from modules.certifications.presentation.routers.admin_certification_router import (
    router as admin_certification_router,
)
from modules.configuration.presentation.exception_handlers import (
    register_configuration_exception_handlers,
)
from modules.configuration.presentation.public.routers.public_configuration_router import (  # noqa: E501
    router as public_configuration_router,
)
from modules.configuration.presentation.routers.admin_configuration_router import (
    router as admin_configuration_router,
)
from modules.experience.presentation.exception_handlers import (
    register_experience_exception_handlers,
)
from modules.experience.presentation.public.routers.public_experience_router import (
    router as public_experience_router,
)
from modules.experience.presentation.routers.admin_experience_router import (
    router as admin_experience_router,
)
from modules.media.presentation.exception_handlers import (
    register_media_exception_handlers,
)
from modules.media.presentation.public.routers.public_media_router import (
    router as public_media_router,
)
from modules.media.presentation.routers.admin_media_router import (
    router as admin_media_router,
)
from modules.observability.infrastructure.middleware.request_middleware import (
    ExceptionReportingMiddleware,
    RequestContextMiddleware,
    RequestLoggingMiddleware,
)
from modules.projects.presentation.exception_handlers import (
    register_project_exception_handlers,
)
from modules.projects.presentation.public.routers.public_project_router import (
    router as public_project_router,
)
from modules.projects.presentation.routers.admin_project_router import (
    router as admin_project_router,
)
from modules.search.presentation.exception_handlers import (
    register_search_exception_handlers,
)
from modules.search.presentation.public.routers.public_search_router import (
    router as public_search_router,
)
from modules.services.presentation.exception_handlers import (
    register_service_exception_handlers,
)
from modules.services.presentation.routers.admin_service_router import (
    router as admin_service_router,
)
from modules.technologies.presentation.exception_handlers import (
    register_technology_exception_handlers,
)
from modules.technologies.presentation.public.routers.public_technology_router import (  # noqa: E501
    router as public_technology_router,
)
from modules.technologies.presentation.routers.admin_technology_router import (
    router as admin_technology_router,
)
from presentation.health.router import router as health_router


def create_app() -> FastAPI:
    settings = load_settings()
    bootstrap_observability(settings)
    bootstrap_ai_foundation(settings)
    bootstrap_background_jobs(settings)
    app = FastAPI(title="CMD Portfolio Backend")
    if is_observability_middleware_enabled(settings):
        observability = get_observability_coordinator()
        app.add_middleware(
            ExceptionReportingMiddleware,
            observability=observability,
        )
        app.add_middleware(
            RequestLoggingMiddleware,
            performance_monitor=get_performance_monitor_port(),
        )
    app.add_middleware(RequestContextMiddleware, settings=settings)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_auth_exception_handlers(app)
    register_media_exception_handlers(app)
    register_technology_exception_handlers(app)
    register_service_exception_handlers(app)
    register_experience_exception_handlers(app)
    register_certification_exception_handlers(app)
    register_project_exception_handlers(app)
    register_blog_exception_handlers(app)
    register_architecture_exception_handlers(app)
    register_ai_showcase_exception_handlers(app)
    register_configuration_exception_handlers(app)
    register_search_exception_handlers(app)
    app.include_router(health_router)
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(admin_media_router, prefix="/api/v1")
    app.include_router(public_media_router, prefix="/api/v1")
    app.include_router(admin_technology_router, prefix="/api/v1")
    app.include_router(public_technology_router, prefix="/api/v1")
    app.include_router(admin_service_router, prefix="/api/v1")
    app.include_router(admin_experience_router, prefix="/api/v1")
    app.include_router(public_experience_router, prefix="/api/v1")
    app.include_router(admin_certification_router, prefix="/api/v1")
    app.include_router(public_certification_router, prefix="/api/v1")
    app.include_router(admin_project_router, prefix="/api/v1")
    app.include_router(admin_blog_category_router, prefix="/api/v1")
    app.include_router(admin_blog_tag_router, prefix="/api/v1")
    app.include_router(admin_blog_post_router, prefix="/api/v1")
    app.include_router(admin_architecture_router, prefix="/api/v1")
    app.include_router(admin_ai_showcase_router, prefix="/api/v1")
    app.include_router(admin_configuration_router, prefix="/api/v1")
    app.include_router(public_configuration_router, prefix="/api/v1")
    app.include_router(public_project_router, prefix="/api/v1")
    app.include_router(public_blog_post_router, prefix="/api/v1")
    app.include_router(public_architecture_router, prefix="/api/v1")
    app.include_router(public_ai_showcase_router, prefix="/api/v1")
    app.include_router(public_search_router, prefix="/api/v1")
    return app


app = create_app()


def main() -> None:
    """Application entry point."""


if __name__ == "__main__":
    main()
