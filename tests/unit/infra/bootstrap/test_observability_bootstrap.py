from core.config import clear_settings_cache
from infra.bootstrap.observability import (
    bootstrap_observability,
    clear_observability_cache,
    get_analytics_port,
    get_error_tracker_port,
    get_performance_monitor_port,
    is_observability_middleware_enabled,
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


def test_bootstrap_observability_with_observability_disabled(
    monkeypatch,
) -> None:
    monkeypatch.setenv("OBSERVABILITY_DISABLED", "true")
    clear_settings_cache()
    clear_observability_cache()

    bootstrap_observability()

    assert isinstance(get_error_tracker_port(), NoOpErrorTracker)
    assert isinstance(get_analytics_port(), NoOpAnalyticsTracker)
    assert isinstance(get_performance_monitor_port(), NoOpPerformanceMonitor)
    assert is_observability_middleware_enabled() is False

    clear_observability_cache()
    clear_settings_cache()


def test_bootstrap_observability_with_features_enabled_uses_noop_by_default(
    monkeypatch,
) -> None:
    monkeypatch.setenv("OBSERVABILITY_DISABLED", "false")
    monkeypatch.setenv("ERROR_TRACKING_ENABLED", "true")
    monkeypatch.setenv("ANALYTICS_ENABLED", "true")
    monkeypatch.setenv("PERFORMANCE_MONITORING_ENABLED", "true")
    clear_settings_cache()
    clear_observability_cache()

    bootstrap_observability()

    assert isinstance(get_error_tracker_port(), NoOpErrorTracker)
    assert isinstance(get_analytics_port(), NoOpAnalyticsTracker)
    assert isinstance(get_performance_monitor_port(), NoOpPerformanceMonitor)
    assert is_observability_middleware_enabled() is True

    clear_observability_cache()
    clear_settings_cache()
