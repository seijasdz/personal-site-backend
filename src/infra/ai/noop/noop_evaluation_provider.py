from core.ai.ports.evaluation_provider import EvaluationProvider
from core.ai.types import EvaluationResult


class NoOpEvaluationProvider(EvaluationProvider):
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
        return EvaluationResult(score=0.0, passed=False)

    async def health_check(self) -> bool:
        return True
