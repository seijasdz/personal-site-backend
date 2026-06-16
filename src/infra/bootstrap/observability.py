from functools import lru_cache

from core.config import Settings, load_settings
from core.logging import configure_logging
from modules.observability.application.services.observability_coordinator import (
    ObservabilityCoordinator,
)
from modules.observability.domain.ports.analytics_port import AnalyticsPort
from modules.observability.domain.ports.error_tracker_port import ErrorTrackerPort
from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)
from modules.observability.infrastructure.adapters.noop_analytics_tracker import (
    NoOpAnalyticsTracker,
)
from modules.observability.infrastructure.adapters.noop_error_tracker import (
    NoOpErrorTracker,
)
from modules.observability.infrastructure.adapters.noop_performance_monitor import (
    NoOpPerformanceMonitor,
)


@lru_cache
def get_error_tracker_port() -> ErrorTrackerPort:
    settings = load_settings()
    if settings.observability_disabled or not settings.error_tracking_enabled:
        return NoOpErrorTracker()
    return NoOpErrorTracker()


@lru_cache
def get_analytics_port() -> AnalyticsPort:
    settings = load_settings()
    if settings.observability_disabled or not settings.analytics_enabled:
        return NoOpAnalyticsTracker()
    return NoOpAnalyticsTracker()


@lru_cache
def get_performance_monitor_port() -> PerformanceMonitorPort:
    settings = load_settings()
    if settings.observability_disabled or not settings.performance_monitoring_enabled:
        return NoOpPerformanceMonitor()
    return NoOpPerformanceMonitor()


@lru_cache
def get_observability_coordinator() -> ObservabilityCoordinator:
    return ObservabilityCoordinator(
        error_tracker=get_error_tracker_port(),
        analytics=get_analytics_port(),
        performance_monitor=get_performance_monitor_port(),
    )


def bootstrap_observability(settings: Settings | None = None) -> None:
    resolved_settings = settings or load_settings()
    configure_logging(resolved_settings)


def is_observability_middleware_enabled(settings: Settings | None = None) -> bool:
    resolved_settings = settings or load_settings()
    return not resolved_settings.observability_disabled


def clear_observability_cache() -> None:
    get_error_tracker_port.cache_clear()
    get_analytics_port.cache_clear()
    get_performance_monitor_port.cache_clear()
    get_observability_coordinator.cache_clear()
