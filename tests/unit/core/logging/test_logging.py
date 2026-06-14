import json
import logging
from collections.abc import Iterator

import pytest
import structlog

from core.config import Environment, LogLevel
from core.logging import configure_logging, get_logger
from tests.helpers.settings import make_test_settings


@pytest.fixture(autouse=True)
def reset_logging_state() -> Iterator[None]:
    root_logger = logging.getLogger()
    original_handlers = root_logger.handlers[:]
    original_level = root_logger.level
    yield
    root_logger.handlers.clear()
    root_logger.handlers.extend(original_handlers)
    root_logger.setLevel(original_level)
    structlog.reset_defaults()


def test_configure_logging_sets_root_log_level() -> None:
    settings = make_test_settings(
        app_env=Environment.TEST,
        log_level=LogLevel.WARNING,
    )

    configure_logging(settings)

    assert logging.getLogger().level == logging.WARNING


def test_get_logger_returns_bound_logger() -> None:
    configure_logging(make_test_settings(app_env=Environment.TEST))

    logger = get_logger("core.test")

    assert hasattr(logger, "info")
    assert hasattr(logger, "error")


def test_get_logger_without_name_returns_bound_logger() -> None:
    configure_logging(make_test_settings(app_env=Environment.TEST))

    logger = get_logger()

    assert hasattr(logger, "info")
    assert hasattr(logger, "error")


def test_production_logging_emits_json(capsys: pytest.CaptureFixture[str]) -> None:
    settings = make_test_settings(
        app_env=Environment.PRODUCTION,
        log_level=LogLevel.INFO,
        debug=False,
    )

    configure_logging(settings)
    get_logger("core.test").info("application_started", component="bootstrap")

    output = capsys.readouterr().out.strip()
    parsed = json.loads(output)

    assert parsed["event"] == "application_started"
    assert parsed["component"] == "bootstrap"
    assert parsed["app_env"] == "production"
    assert parsed["app_name"] == "CMD Portfolio Backend"
    assert parsed["level"] == "info"


def test_local_logging_uses_console_renderer(
    capsys: pytest.CaptureFixture[str],
) -> None:
    settings = make_test_settings(
        app_env=Environment.LOCAL,
        log_level=LogLevel.INFO,
    )

    configure_logging(settings)
    get_logger("core.test").info("application_started", component="bootstrap")

    output = capsys.readouterr().out

    assert "application_started" in output
    assert "component" in output
    assert "bootstrap" in output
    assert "app_env" in output
    assert "local" in output

    with pytest.raises(json.JSONDecodeError):
        json.loads(output.strip())


def test_log_level_filters_messages(capsys: pytest.CaptureFixture[str]) -> None:
    settings = make_test_settings(
        app_env=Environment.PRODUCTION,
        log_level=LogLevel.ERROR,
        debug=False,
    )

    configure_logging(settings)
    logger = get_logger("core.test")
    logger.info("ignored_event")
    logger.error("recorded_event")

    output = capsys.readouterr().out.strip()

    assert "ignored_event" not in output
    assert "recorded_event" in output


def test_configure_logging_uses_provided_settings(
    capsys: pytest.CaptureFixture[str],
) -> None:
    settings = make_test_settings(
        app_name="Custom Backend",
        app_env=Environment.STAGING,
        log_level=LogLevel.INFO,
        debug=False,
    )

    configure_logging(settings)
    get_logger("core.test").info("configured")

    output = capsys.readouterr().out.strip()
    parsed = json.loads(output)

    assert parsed["app_name"] == "Custom Backend"
    assert parsed["app_env"] == "staging"
