from modules.observability.domain.ports.error_tracker_port import ErrorTrackerPort
from modules.observability.infrastructure.adapters.noop_error_tracker import (
    NoOpErrorTracker,
)


def test_noop_error_tracker_accepts_exception() -> None:
    tracker: ErrorTrackerPort = NoOpErrorTracker()

    tracker.capture_exception(RuntimeError("test failure"))


def test_noop_error_tracker_accepts_message() -> None:
    tracker: ErrorTrackerPort = NoOpErrorTracker()

    tracker.capture_message("critical event", level="warning")
