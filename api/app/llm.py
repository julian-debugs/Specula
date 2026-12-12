"""LLM provider interface with a fallback chain (M2).

Planned: all providers speak the OpenAI-compatible chat protocol
(OpenRouter, Groq, Gemini, Ollama), so a provider is pure configuration:
base URL, API key and model name. On HTTP 429 or a timeout the next
provider in the chain is tried. Responses are validated with Pydantic.
"""

from typing import Protocol


class LLMProvider(Protocol):
    name: str

    def complete(self, system: str, user: str) -> str: ...
