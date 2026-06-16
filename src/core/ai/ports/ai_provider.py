from abc import ABC, abstractmethod


class AIProvider(ABC):
    @abstractmethod
    async def generate_text(
        self,
        prompt: str,
        *,
        context: dict[str, str] | None = None,
    ) -> str: ...

    @abstractmethod
    async def health_check(self) -> bool: ...
