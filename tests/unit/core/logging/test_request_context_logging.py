import json
import logging

import pytest
import structlog

from core.config import Environment, LogLevel
from core.logging import configure_logging, get_logger
from core.logging.request_context import RequestContext, set_request_context
from tests.helpers.settings import make_test_settings


@pytest.fixture(autouse=True)
def reset_logging_state():
    root_logger = logging.getLogger()
    original_handlers = root_logger.handlers[:]
    original_level = root_logger.level
    yield
    root_logger.handlers.clear()
    root_logger.handlers.extend(original_handlers)
    root_logger.setLevel(original_level)
    structlog.reset_defaults()


def test_logging_includes_request_context_fields(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(
        make_test_settings(
            app_env=Environment.PRODUCTION,
            log_level=LogLevel.INFO,
            debug=False,
        )
    )
    set_request_context(
        RequestContext(request_id="req-123", correlation_id="corr-456")
    )
    get_logger("core.test").info("request_handled")

    output = capsys.readouterr().out.strip()
    parsed = json.loads(output)

    assert parsed["event"] == "request_handled"
    assert parsed["request_id"] == "req-123"
    assert parsed["correlation_id"] == "corr-456"
