from modules.observability.domain.ports.analytics_port import AnalyticsPort
from modules.observability.domain.ports.error_tracker_port import ErrorTrackerPort
from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)
from modules.observability.domain.value_objects.analytics_event import AnalyticsEvent


class ObservabilityCoordinator:
    """Safe observability facade — provider failures never break business flow."""

    def __init__(
        self,
        *,
        error_tracker: ErrorTrackerPort,
        analytics: AnalyticsPort,
        performance_monitor: PerformanceMonitorPort,
    ) -> None:
        self._error_tracker = error_tracker
        self._analytics = analytics
        self._performance_monitor = performance_monitor

    def capture_exception(
        self,
        exception: BaseException,
        *,
        context: dict[str, str] | None = None,
    ) -> None:
        try:
            self._error_tracker.capture_exception(exception, context=context)
        except Exception:
            return None

    def capture_message(
        self,
        message: str,
        *,
        level: str = "error",
        context: dict[str, str] | None = None,
    ) -> None:
        try:
            self._error_tracker.capture_message(
                message,
                level=level,
                context=context,
            )
        except Exception:
            return None

    def track_event(self, event: AnalyticsEvent) -> None:
        try:
            self._analytics.track_event(event)
        except Exception:
            return None

    def record_duration(
        self,
        name: str,
        duration_ms: float,
        *,
        tags: dict[str, str] | None = None,
    ) -> None:
        try:
            self._performance_monitor.record_duration(
                name,
                duration_ms,
                tags=tags,
            )
        except Exception:
            return None

    def record_counter(
        self,
        name: str,
        *,
        value: int = 1,
        tags: dict[str, str] | None = None,
    ) -> None:
        try:
            self._performance_monitor.record_counter(
                name,
                value=value,
                tags=tags,
            )
        except Exception:
            return None

    @property
    def performance_monitor(self) -> PerformanceMonitorPort:
        return _SafePerformanceMonitor(self)


class _SafePerformanceMonitor(PerformanceMonitorPort):
    def __init__(self, coordinator: ObservabilityCoordinator) -> None:
        self._coordinator = coordinator

    def record_duration(
        self,
        name: str,
        duration_ms: float,
        *,
        tags: dict[str, str] | None = None,
    ) -> None:
        self._coordinator.record_duration(name, duration_ms, tags=tags)

    def record_counter(
        self,
        name: str,
        *,
        value: int = 1,
        tags: dict[str, str] | None = None,
    ) -> None:
        self._coordinator.record_counter(name, value=value, tags=tags)
