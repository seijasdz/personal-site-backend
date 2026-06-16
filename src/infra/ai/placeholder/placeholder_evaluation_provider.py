from core.ai.exceptions import AIProviderNotConfiguredError
from core.ai.ports.evaluation_provider import EvaluationProvider
from core.ai.types import EvaluationResult


class PlaceholderEvaluationProvider(EvaluationProvider):
    def __init__(self, *, mode: str) -> None:
        self._mode = mode

    async def evaluate(
        self,
        *,
        input_text: str,
        output_text: str,
        criteria: dict[str, str] | None = None,
    ) -> EvaluationResult:
        _ = input_text
        _ = output_text
        _ = criteria
        raise AIProviderNotConfiguredError(
            f"Evaluation provider is not configured for mode={self._mode}."
        )

    async def health_check(self) -> bool:
        return False
