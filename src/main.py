from fastapi import FastAPI

from modules.auth.presentation.exception_handlers import (
    register_auth_exception_handlers,
)
from modules.auth.presentation.routers.auth_router import router as auth_router
from modules.media.presentation.exception_handlers import (
    register_media_exception_handlers,
)
from modules.media.presentation.routers.admin_media_router import (
    router as admin_media_router,
)
from presentation.health.router import router as health_router


def create_app() -> FastAPI:
    app = FastAPI(title="CMD Portfolio Backend")
    register_auth_exception_handlers(app)
    register_media_exception_handlers(app)
    app.include_router(health_router)
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(admin_media_router, prefix="/api/v1")
    return app


app = create_app()


def main() -> None:
    """Application entry point."""


if __name__ == "__main__":
    main()
