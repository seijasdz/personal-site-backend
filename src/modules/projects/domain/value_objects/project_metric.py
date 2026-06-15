from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectMetric:
    label: str
    value: str
