class LLMClient:
    """Placeholder interface; no external LLM calls are made in this MVP."""

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key

    def ask(self, prompt: str) -> str:
        if not self.api_key:
            raise ValueError("LLM API key is not configured.")
        raise NotImplementedError("LLM integration will be implemented in a later milestone.")
