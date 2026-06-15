from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectLink:
    label: str
    url: str
    type: str
