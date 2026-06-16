from core.ai.ports.ai_provider import AIProvider


class NoOpAIProvider(AIProvider):
    async def generate_text(
        self,
        prompt: str,
        *,
        context: dict[str, str] | None = None,
    ) -> str:
        _ = prompt
        _ = context
        return ""

    async def health_check(self) -> bool:
        return True
