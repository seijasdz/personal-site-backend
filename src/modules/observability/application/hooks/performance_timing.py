import time
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager, contextmanager

from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)


@contextmanager
def measure_duration(
    monitor: PerformanceMonitorPort,
    name: str,
    *,
    tags: dict[str, str] | None = None,
) -> Iterator[None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        duration_ms = (time.perf_counter() - start) * 1000
        try:
            monitor.record_duration(name, duration_ms, tags=tags)
        except Exception:
            pass


@asynccontextmanager
async def measure_duration_async(
    monitor: PerformanceMonitorPort,
    name: str,
    *,
    tags: dict[str, str] | None = None,
) -> AsyncIterator[None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        duration_ms = (time.perf_counter() - start) * 1000
        try:
            monitor.record_duration(name, duration_ms, tags=tags)
        except Exception:
            pass
