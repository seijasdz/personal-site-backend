from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)
from modules.observability.infrastructure.adapters.noop_performance_monitor import (
    NoOpPerformanceMonitor,
)


def test_noop_performance_monitor_accepts_duration() -> None:
    monitor: PerformanceMonitorPort = NoOpPerformanceMonitor()

    monitor.record_duration("search.content", 12.5, tags={"content_type": "project"})


def test_noop_performance_monitor_accepts_counter() -> None:
    monitor: PerformanceMonitorPort = NoOpPerformanceMonitor()

    monitor.record_counter("http.request", value=1, tags={"status_code": "200"})
