from fastapi import Request
from fastapi.responses import JSONResponse

from modules.configuration.application.exceptions.configuration_application_errors import (  # noqa: E501
    ConfigurationApplicationError,
    HomeConfigNotFoundError,
    InvalidHomeConfigOperationError,
    InvalidSiteSettingsOperationError,
    MediaReferenceNotFoundError,
    SiteSettingsNotFoundError,
)


def register_configuration_exception_handlers(app) -> None:
    @app.exception_handler(SiteSettingsNotFoundError)
    async def handle_site_settings_not_found(
        _request: Request,
        exc: SiteSettingsNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(HomeConfigNotFoundError)
    async def handle_home_config_not_found(
        _request: Request,
        exc: HomeConfigNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(InvalidSiteSettingsOperationError)
    async def handle_invalid_site_settings_operation(
        _request: Request,
        exc: InvalidSiteSettingsOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(InvalidHomeConfigOperationError)
    async def handle_invalid_home_config_operation(
        _request: Request,
        exc: InvalidHomeConfigOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(MediaReferenceNotFoundError)
    async def handle_media_reference_not_found(
        _request: Request,
        exc: MediaReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(ConfigurationApplicationError)
    async def handle_configuration_application_error(
        _request: Request,
        exc: ConfigurationApplicationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
