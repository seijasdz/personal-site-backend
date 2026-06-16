class AIProviderNotConfiguredError(RuntimeError):
    """Raised when an AI provider operation is invoked without a configured adapter."""
