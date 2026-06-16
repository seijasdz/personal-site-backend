from modules.observability.domain.ports.analytics_port import AnalyticsPort
from modules.observability.domain.value_objects.analytics_event import AnalyticsEvent
from modules.observability.infrastructure.adapters.noop_analytics_tracker import (
    NoOpAnalyticsTracker,
)


def test_noop_analytics_tracker_accepts_events() -> None:
    tracker: AnalyticsPort = NoOpAnalyticsTracker()

    tracker.track_event(
        AnalyticsEvent(
            event_name="content_viewed",
            properties={"slug": "portfolio-platform"},
        )
    )
