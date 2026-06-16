from modules.observability.application.services.observability_coordinator import (
    ObservabilityCoordinator,
)
from modules.observability.domain.ports.analytics_port import AnalyticsPort
from modules.observability.domain.ports.error_tracker_port import ErrorTrackerPort
from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)
from modules.observability.domain.value_objects.analytics_event import AnalyticsEvent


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


class FailingAnalyticsTracker(AnalyticsPort):
    def track_event(self, event: AnalyticsEvent) -> None:
        raise RuntimeError("analytics unavailable")


class FailingPerformanceMonitor(PerformanceMonitorPort):
    def record_duration(
        self,
        name: str,
        duration_ms: float,
        *,
        tags: dict[str, str] | None = None,
    ) -> None:
        raise RuntimeError("performance monitor unavailable")

    def record_counter(
        self,
        name: str,
        *,
        value: int = 1,
        tags: dict[str, str] | None = None,
    ) -> None:
        raise RuntimeError("performance monitor unavailable")


def test_observability_coordinator_swallows_error_tracker_failures() -> None:
    coordinator = ObservabilityCoordinator(
        error_tracker=FailingErrorTracker(),
        analytics=FailingAnalyticsTracker(),
        performance_monitor=FailingPerformanceMonitor(),
    )

    coordinator.capture_exception(RuntimeError("business failure"))
    coordinator.capture_message("message")
    coordinator.track_event(AnalyticsEvent(event_name="test"))
    coordinator.record_duration("search.content", 1.0)
    coordinator.record_counter("http.request")
