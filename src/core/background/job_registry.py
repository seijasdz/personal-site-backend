from collections.abc import Awaitable, Callable

from core.background.exceptions import (
    BackgroundJobAlreadyRegisteredError,
    BackgroundJobNotFoundError,
)
from core.background.types import BackgroundJobEnvelope

JobHandler = Callable[[BackgroundJobEnvelope], Awaitable[None]]


class JobRegistry:
    def __init__(self) -> None:
        self._handlers: dict[str, JobHandler] = {}

    def register(self, job_name: str, handler: JobHandler) -> None:
        if job_name in self._handlers:
            raise BackgroundJobAlreadyRegisteredError(job_name)
        self._handlers[job_name] = handler

    def get(self, job_name: str) -> JobHandler:
        try:
            return self._handlers[job_name]
        except KeyError as exc:
            raise BackgroundJobNotFoundError(job_name) from exc

    def list_job_names(self) -> list[str]:
        return sorted(self._handlers)

    def is_registered(self, job_name: str) -> bool:
        return job_name in self._handlers
