from abc import ABC, abstractmethod

from modules.observability.domain.value_objects.analytics_event import AnalyticsEvent


class AnalyticsPort(ABC):
    @abstractmethod
    def track_event(self, event: AnalyticsEvent) -> None: ...
