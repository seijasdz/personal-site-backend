from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)


class FakePerformanceMonitor(PerformanceMonitorPort):
    def __init__(self) -> None:
        self.duration_calls: list[tuple[str, float, dict[str, str] | None]] = []
        self.counter_calls: list[tuple[str, int, dict[str, str] | None]] = []

    def record_duration(
        self,
        name: str,
        duration_ms: float,
        *,
        tags: dict[str, str] | None = None,
    ) -> None:
        self.duration_calls.append((name, duration_ms, tags))

    def record_counter(
        self,
        name: str,
        *,
        value: int = 1,
        tags: dict[str, str] | None = None,
    ) -> None:
        self.counter_calls.append((name, value, tags))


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
