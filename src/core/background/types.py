from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol


class JobPayload(Protocol):
    def to_kwargs(self) -> dict[str, str | int | float | bool | None]: ...


@dataclass(frozen=True)
class JobEnqueueResult:
    job_id: str
    job_name: str
    status: str = "accepted"


@dataclass(frozen=True)
class JobScheduleResult:
    schedule_id: str
    job_name: str
    run_at: datetime
    status: str = "scheduled"


@dataclass(frozen=True)
class BackgroundJobEnvelope:
    job_name: str
    data: dict[str, str | int | float | bool | None] = field(default_factory=dict)
