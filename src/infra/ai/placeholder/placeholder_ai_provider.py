from core.ai.exceptions import AIProviderNotConfiguredError
from core.ai.ports.ai_provider import AIProvider


class PlaceholderAIProvider(AIProvider):
    def __init__(self, *, mode: str) -> None:
        self._mode = mode

    async def generate_text(
        self,
        prompt: str,
        *,
        context: dict[str, str] | None = None,
    ) -> str:
        _ = prompt
        _ = context
        raise AIProviderNotConfiguredError(
            f"AI provider is not configured for mode={self._mode}."
        )

    async def health_check(self) -> bool:
        return False
