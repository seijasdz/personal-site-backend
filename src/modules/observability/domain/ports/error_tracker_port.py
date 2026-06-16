from abc import ABC, abstractmethod


class ErrorTrackerPort(ABC):
    @abstractmethod
    def capture_exception(
        self,
        exception: BaseException,
        *,
        context: dict[str, str] | None = None,
    ) -> None: ...

    @abstractmethod
    def capture_message(
        self,
        message: str,
        *,
        level: str = "error",
        context: dict[str, str] | None = None,
    ) -> None: ...
