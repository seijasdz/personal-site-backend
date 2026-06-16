from modules.observability.domain.ports.error_tracker_port import ErrorTrackerPort


class NoOpErrorTracker(ErrorTrackerPort):
    def capture_exception(
        self,
        exception: BaseException,
        *,
        context: dict[str, str] | None = None,
    ) -> None:
        return None

    def capture_message(
        self,
        message: str,
        *,
        level: str = "error",
        context: dict[str, str] | None = None,
    ) -> None:
        return None
