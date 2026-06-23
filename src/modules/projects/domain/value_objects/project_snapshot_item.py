from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectSnapshotItem:
    """Descriptive project metadata for quick evaluation (role, duration, team size)."""

    label: str
    value: str
