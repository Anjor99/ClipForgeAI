from time import perf_counter

import httpx

from clipforge.core.config import get_settings
from clipforge.infrastructure.providers.llm.base import (
    GenerationResult,
    LLMProvider,
)


class OllamaProvider(LLMProvider):

    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = httpx.AsyncClient(
            base_url=self.settings.ollama_base_url.rstrip("/"),
            timeout=self.settings.ollama_timeout_seconds,
        )

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        response_format: str | None = None,
        max_output_tokens: int = 2048,
    ) -> GenerationResult:

        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt,
            })

        messages.append({
            "role": "user",
            "content": prompt,
        })

        payload = {
            "model": self.settings.ollama_model,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {
                "temperature": 0.3,
                "num_predict": max_output_tokens,
            },
        }

        if response_format == "json":
            payload["format"] = "json"

        start = perf_counter()

        response = await self.client.post("/api/chat", json=payload)
        response.raise_for_status()

        data = response.json()
        latency = int((perf_counter() - start) * 1000)

        content = data.get("message", {}).get("content")

        if not content:
            raise RuntimeError("Ollama returned an empty response.")

        return GenerationResult(
            content=content,
            provider="ollama",
            model=self.settings.ollama_model,
            input_tokens=data.get("prompt_eval_count", 0),
            output_tokens=data.get("eval_count", 0),
            latency_ms=latency,
        )

    async def close(self) -> None:
        await self.client.aclose()