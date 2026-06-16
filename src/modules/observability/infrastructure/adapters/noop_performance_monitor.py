from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)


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
