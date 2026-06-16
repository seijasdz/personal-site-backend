import pytest
from tests.helpers.observability import (
    FailingPerformanceMonitor,
    FakePerformanceMonitor,
)

from modules.observability.application.hooks.performance_timing import (
    measure_duration,
    measure_duration_async,
)


def test_measure_duration_records_elapsed_time() -> None:
    monitor = FakePerformanceMonitor()

    with measure_duration(monitor, "search.content", tags={"source": "test"}):
        pass

    assert len(monitor.duration_calls) == 1
    name, duration_ms, tags = monitor.duration_calls[0]
    assert name == "search.content"
    assert duration_ms >= 0
    assert tags == {"source": "test"}


def test_measure_duration_swallows_monitor_failures() -> None:
    with measure_duration(FailingPerformanceMonitor(), "search.content"):
        pass


def test_measure_duration_propagates_wrapped_exception() -> None:
    monitor = FakePerformanceMonitor()

    with pytest.raises(RuntimeError, match="business failure"):
        with measure_duration(monitor, "search.content"):
            raise RuntimeError("business failure")

    assert len(monitor.duration_calls) == 1


@pytest.mark.asyncio
async def test_measure_duration_async_records_elapsed_time() -> None:
    monitor = FakePerformanceMonitor()

    async with measure_duration_async(monitor, "discovery.related_projects"):
        pass

    assert len(monitor.duration_calls) == 1
    name, duration_ms, tags = monitor.duration_calls[0]
    assert name == "discovery.related_projects"
    assert duration_ms >= 0
    assert tags is None


@pytest.mark.asyncio
async def test_measure_duration_async_swallows_monitor_failures() -> None:
    async with measure_duration_async(FailingPerformanceMonitor(), "search.content"):
        pass


@pytest.mark.asyncio
async def test_measure_duration_async_propagates_wrapped_exception() -> None:
    monitor = FakePerformanceMonitor()

    with pytest.raises(RuntimeError, match="business failure"):
        async with measure_duration_async(monitor, "search.content"):
            raise RuntimeError("business failure")

    assert len(monitor.duration_calls) == 1
