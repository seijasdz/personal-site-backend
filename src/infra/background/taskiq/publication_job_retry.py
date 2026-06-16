from modules.scheduled_publication.application.contracts.publication_job_names import (
    PUBLICATION_JOB_NAMES,
)

PUBLICATION_JOB_MAX_RETRIES = 3
PUBLICATION_JOB_RETRY_DELAY_SECONDS = 60


def publication_job_retry_labels(job_name: str) -> dict[str, int]:
    if job_name in PUBLICATION_JOB_NAMES:
        return {
            "max_retries": PUBLICATION_JOB_MAX_RETRIES,
            "retry_delay": PUBLICATION_JOB_RETRY_DELAY_SECONDS,
        }
    return {}
