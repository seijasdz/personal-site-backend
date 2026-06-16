from core.background.job_registry import JobRegistry
from core.background.types import BackgroundJobEnvelope
from modules.scheduled_publication.application.contracts.publication_job_names import (
    PUBLICATION_JOB_NAMES,
)
from modules.scheduled_publication.infrastructure.jobs.register_publication_jobs import (
    register_publication_jobs,
)


def test_register_publication_jobs_registers_all_publication_handlers() -> None:
    registry = JobRegistry()
    register_publication_jobs(registry)

    for job_name in PUBLICATION_JOB_NAMES:
        assert registry.is_registered(job_name) is True


async def test_publish_scheduled_blog_post_job_handler_invokes_use_case(
    monkeypatch,
) -> None:
    calls: list[object] = []

    class _FakeUseCase:
        async def execute(self, command: object) -> None:
            calls.append(command)

    def _fake_builder() -> _FakeUseCase:
        return _FakeUseCase()

    monkeypatch.setattr(
        "infra.bootstrap.scheduled_publication.build_publish_scheduled_blog_post_use_case",
        _fake_builder,
    )

    registry = JobRegistry()
    register_publication_jobs(registry)
    handler = registry.get("publication.publish_scheduled_blog_post")

    await handler(
        BackgroundJobEnvelope(
            job_name="publication.publish_scheduled_blog_post",
            data={
                "blog_post_id": "00000000-0000-0000-0000-000000000001",
                "actor_id": "00000000-0000-0000-0000-000000000002",
            },
        )
    )

    assert len(calls) == 1
