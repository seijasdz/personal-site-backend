from abc import ABC, abstractmethod

from core.ai.types import EvaluationResult


class EvaluationProvider(ABC):
    @abstractmethod
    async def evaluate(
        self,
        *,
        input_text: str,
        output_text: str,
        criteria: dict[str, str] | None = None,
    ) -> EvaluationResult: ...

    @abstractmethod
    async def health_check(self) -> bool: ...
