from typing import Any

from taskiq.abc.broker import AsyncBroker
from taskiq.decor import AsyncTaskiqDecoratedTask

from core.background.exceptions import BackgroundJobNotFoundError
from core.background.job_registry import JobRegistry
from core.background.types import BackgroundJobEnvelope
from infra.background.taskiq.publication_job_retry import publication_job_retry_labels


class TaskiqJobBinder:
    def __init__(
        self,
        *,
        broker: AsyncBroker,
        registry: JobRegistry,
    ) -> None:
        self._broker = broker
        self._registry = registry
        self._tasks: dict[str, AsyncTaskiqDecoratedTask[Any, Any]] = {}

    def bind_all(self) -> None:
        for job_name in self._registry.list_job_names():
            self.bind_job(job_name)

    def bind_job(self, job_name: str) -> AsyncTaskiqDecoratedTask[Any, Any]:
        if job_name in self._tasks:
            return self._tasks[job_name]

        handler = self._registry.get(job_name)
        retry_labels = publication_job_retry_labels(job_name)

        @self._broker.task(task_name=job_name, **retry_labels)
        async def task_wrapper(**kwargs: object) -> None:
            envelope = BackgroundJobEnvelope(
                job_name=job_name,
                data=_normalize_task_kwargs(kwargs),
            )
            await handler(envelope)

        self._tasks[job_name] = task_wrapper
        return task_wrapper

    def get_task(self, job_name: str) -> AsyncTaskiqDecoratedTask[Any, Any]:
        try:
            return self._tasks[job_name]
        except KeyError as exc:
            raise BackgroundJobNotFoundError(job_name) from exc

    def list_bound_job_names(self) -> list[str]:
        return sorted(self._tasks)


def _normalize_task_kwargs(
    kwargs: dict[str, object],
) -> dict[str, str | int | float | bool | None]:
    normalized: dict[str, str | int | float | bool | None] = {}
    for key, value in kwargs.items():
        if isinstance(value, (str, int, float, bool)) or value is None:
            normalized[key] = value
        else:
            normalized[key] = str(value)
    return normalized
