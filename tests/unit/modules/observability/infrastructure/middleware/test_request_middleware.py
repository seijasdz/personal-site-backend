import logging
from dataclasses import dataclass

import pytest
import structlog
from fastapi import FastAPI
from fastapi.testclient import TestClient
from tests.helpers.observability import (
    FailingPerformanceMonitor,
    FakePerformanceMonitor,
)
from tests.helpers.settings import make_test_settings

from core.logging import configure_logging
from core.logging.request_context import clear_request_context, get_request_context
from modules.observability.application.services.observability_coordinator import (
    ObservabilityCoordinator,
)
from modules.observability.domain.ports.analytics_port import AnalyticsPort
from modules.observability.domain.ports.error_tracker_port import ErrorTrackerPort
from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)
from modules.observability.domain.value_objects.analytics_event import AnalyticsEvent
from modules.observability.infrastructure.middleware.request_middleware import (
    ExceptionReportingMiddleware,
    RequestContextMiddleware,
    RequestLoggingMiddleware,
)


@dataclass(frozen=True)
class CapturedException:
    exception: BaseException
    context: dict[str, str] | None = None


class RecordingErrorTracker(ErrorTrackerPort):
    def __init__(self) -> None:
        self.captured: list[CapturedException] = []

    def capture_exception(
        self,
        exception: BaseException,
        *,
        context: dict[str, str] | None = None,
    ) -> None:
        self.captured.append(CapturedException(exception=exception, context=context))

    def capture_message(
        self,
        message: str,
        *,
        level: str = "error",
        context: dict[str, str] | None = None,
    ) -> None:
        return None


class NoOpAnalytics(AnalyticsPort):
    def track_event(self, event: AnalyticsEvent) -> None:
        return None


class NoOpPerformanceMonitor(PerformanceMonitorPort):
    def record_duration(
        self,
        name: str,
        duration_ms: float,
        *,
        tags: dict[str, str] | None = None,
    ) -> None:
        return None

    def record_counter(
        self,
        name: str,
        *,
        value: int = 1,
        tags: dict[str, str] | None = None,
    ) -> None:
        return None


@pytest.fixture(autouse=True)
def reset_logging_state():
    root_logger = logging.getLogger()
    original_handlers = root_logger.handlers[:]
    original_level = root_logger.level
    clear_request_context()
    yield
    root_logger.handlers.clear()
    root_logger.handlers.extend(original_handlers)
    root_logger.setLevel(original_level)
    structlog.reset_defaults()
    clear_request_context()


def test_request_context_middleware_reads_incoming_request_id() -> None:
    settings = make_test_settings()
    app = FastAPI()
    app.add_middleware(RequestContextMiddleware, settings=settings)

    @app.get("/context")
    def read_context() -> dict[str, str | None]:
        context = get_request_context()
        return {
            "request_id": context.request_id if context else None,
            "correlation_id": context.correlation_id if context else None,
        }

    client = TestClient(app)
    response = client.get(
        "/context",
        headers={
            settings.request_id_header: "req-inbound",
            settings.correlation_id_header: "corr-inbound",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "request_id": "req-inbound",
        "correlation_id": "corr-inbound",
    }
    assert response.headers[settings.request_id_header] == "req-inbound"
    assert response.headers[settings.correlation_id_header] == "corr-inbound"
    assert get_request_context() is None


def test_request_context_middleware_defaults_correlation_id_to_request_id() -> None:
    settings = make_test_settings()
    app = FastAPI()
    app.add_middleware(RequestContextMiddleware, settings=settings)

    @app.get("/context")
    def read_context() -> dict[str, str | None]:
        context = get_request_context()
        assert context is not None
        return {
            "request_id": context.request_id,
            "correlation_id": context.correlation_id,
        }

    client = TestClient(app)
    response = client.get("/context")

    assert response.status_code == 200
    body = response.json()
    assert body["request_id"] is not None
    assert body["correlation_id"] == body["request_id"]
    assert response.headers[settings.request_id_header] == body["request_id"]
    assert response.headers[settings.correlation_id_header] == body["request_id"]
    assert get_request_context() is None


def test_request_logging_middleware_records_duration_and_logs_request(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(make_test_settings())
    monitor = FakePerformanceMonitor()
    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware, performance_monitor=monitor)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert len(monitor.duration_calls) == 1
    name, duration_ms, tags = monitor.duration_calls[0]
    assert name == "http.request"
    assert duration_ms >= 0
    assert tags == {
        "method": "GET",
        "path": "/health",
        "status_code": "200",
    }

    output = capsys.readouterr().out
    assert "http_request_completed" in output
    assert "/health" in output


def test_request_logging_middleware_swallows_monitor_failures(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(make_test_settings())
    app = FastAPI()
    app.add_middleware(
        RequestLoggingMiddleware,
        performance_monitor=FailingPerformanceMonitor(),
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert "http_request_completed" in capsys.readouterr().out


def test_exception_reporting_middleware_captures_and_reraises() -> None:
    error_tracker = RecordingErrorTracker()
    coordinator = ObservabilityCoordinator(
        error_tracker=error_tracker,
        analytics=NoOpAnalytics(),
        performance_monitor=NoOpPerformanceMonitor(),
    )
    app = FastAPI()
    app.add_middleware(ExceptionReportingMiddleware, observability=coordinator)

    @app.get("/fail")
    def fail() -> None:
        raise RuntimeError("request failed")

    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/fail")

    assert response.status_code == 500
    assert len(error_tracker.captured) == 1
    captured = error_tracker.captured[0]
    assert isinstance(captured.exception, RuntimeError)
    assert str(captured.exception) == "request failed"
    assert captured.context == {"path": "/fail", "method": "GET"}


def test_exception_reporting_middleware_does_not_break_when_capture_fails() -> None:
    class FailingErrorTracker(ErrorTrackerPort):
        def capture_exception(
            self,
            exception: BaseException,
            *,
            context: dict[str, str] | None = None,
        ) -> None:
            raise RuntimeError("error tracker unavailable")

        def capture_message(
            self,
            message: str,
            *,
            level: str = "error",
            context: dict[str, str] | None = None,
        ) -> None:
            raise RuntimeError("error tracker unavailable")

    coordinator = ObservabilityCoordinator(
        error_tracker=FailingErrorTracker(),
        analytics=NoOpAnalytics(),
        performance_monitor=NoOpPerformanceMonitor(),
    )
    app = FastAPI()
    app.add_middleware(ExceptionReportingMiddleware, observability=coordinator)

    @app.get("/fail")
    def fail() -> None:
        raise ValueError("business failure")

    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/fail")

    assert response.status_code == 500
