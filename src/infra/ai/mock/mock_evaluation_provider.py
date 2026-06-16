from core.ai.ports.evaluation_provider import EvaluationProvider
from core.ai.types import EvaluationResult


class MockEvaluationProvider(EvaluationProvider):
    async def evaluate(
        self,
        *,
        input_text: str,
        output_text: str,
        criteria: dict[str, str] | None = None,
    ) -> EvaluationResult:
        passed = bool(input_text.strip()) and bool(output_text.strip())
        score = 1.0 if passed else 0.0
        details: dict[str, str | float | bool] = {
            "mode": "mock",
            "passed": passed,
        }
        if criteria:
            details["criteria_count"] = float(len(criteria))
        return EvaluationResult(score=score, passed=passed, details=details)

    async def health_check(self) -> bool:
        return True
