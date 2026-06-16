from dataclasses import dataclass, field


@dataclass(frozen=True)
class AnalyticsEvent:
    event_name: str
    properties: dict[str, str | int | float | bool | None] = field(
        default_factory=dict
    )
