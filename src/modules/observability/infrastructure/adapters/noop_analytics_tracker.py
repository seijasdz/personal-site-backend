from modules.observability.domain.ports.analytics_port import AnalyticsPort
from modules.observability.domain.value_objects.analytics_event import AnalyticsEvent


class NoOpAnalyticsTracker(AnalyticsPort):
    def track_event(self, event: AnalyticsEvent) -> None:
        return None
