from abc import ABC, abstractmethod


class PerformanceMonitorPort(ABC):
    @abstractmethod
    def record_duration(
        self,
        name: str,
        duration_ms: float,
        *,
        tags: dict[str, str] | None = None,
    ) -> None: ...

    @abstractmethod
    def record_counter(
        self,
        name: str,
        *,
        value: int = 1,
        tags: dict[str, str] | None = None,
    ) -> None: ...
