from core.ai.ports.ai_provider import AIProvider


class MockAIProvider(AIProvider):
    async def generate_text(
        self,
        prompt: str,
        *,
        context: dict[str, str] | None = None,
    ) -> str:
        context_suffix = ""
        if context:
            context_suffix = f" context_keys={','.join(sorted(context))}"
        return f"[mock-response] {prompt.strip()}{context_suffix}"

    async def health_check(self) -> bool:
        return True
