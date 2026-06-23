from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectMetric:
    """Quantitative project outcomes (latency, users, request volume)."""

    label: str
    value: str
