import logging
import sys

import structlog

from core.config import Environment, LogLevel, Settings, load_settings


def _resolve_log_level(level: LogLevel) -> int:
    return getattr(logging, level.value)


def _select_renderer(environment: Environment) -> structlog.types.Processor:
    if environment in {Environment.PRODUCTION, Environment.STAGING}:
        return structlog.processors.JSONRenderer()
    return structlog.dev.ConsoleRenderer()


def _build_shared_processors(
    settings: Settings,
) -> list[structlog.types.Processor]:
    def add_application_context(
        logger: structlog.types.WrappedLogger,
        method_name: str,
        event_dict: structlog.types.EventDict,
    ) -> structlog.types.EventDict:
        event_dict["app_name"] = settings.app_name
        event_dict["app_env"] = settings.app_env.value
        return event_dict

    def add_request_context_fields(
        logger: structlog.types.WrappedLogger,
        method_name: str,
        event_dict: structlog.types.EventDict,
    ) -> structlog.types.EventDict:
        from core.logging.request_context import get_request_context

        context = get_request_context()
        if context is not None:
            event_dict["request_id"] = context.request_id
            event_dict["correlation_id"] = context.correlation_id
        return event_dict

    return [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        add_application_context,
        add_request_context_fields,
    ]


def configure_logging(settings: Settings | None = None) -> None:
    resolved_settings = settings or load_settings()
    log_level = _resolve_log_level(resolved_settings.log_level)
    shared_processors = _build_shared_processors(resolved_settings)
    renderer = _select_renderer(resolved_settings.app_env)

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)
