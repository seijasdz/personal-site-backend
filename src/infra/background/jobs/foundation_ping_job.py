from dataclasses import dataclass

FOUNDATION_PING_JOB_NAME = "foundation.ping"


@dataclass(frozen=True)
class FoundationPingJobPayload:
    message: str

    def to_kwargs(self) -> dict[str, str]:
        return {"message": self.message}
