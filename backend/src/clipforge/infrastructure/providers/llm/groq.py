from time import perf_counter

from groq import AsyncGroq

from clipforge.core.config import get_settings
from clipforge.infrastructure.providers.llm.base import (
    GenerationResult,
    LLMProvider,
)


class GroqProvider(LLMProvider):

    def __init__(self) -> None:
        self.settings = get_settings()

        if not self.settings.groq_enabled:
            raise RuntimeError("Groq is disabled.")

        if not self.settings.groq_api_key:
            raise ValueError("Groq API key is not configured.")

        if not self.settings.groq_model:
            raise ValueError("Groq model is not configured.")

        self.client = AsyncGroq(
            api_key=self.settings.groq_api_key.get_secret_value(),
            timeout=self.settings.groq_timeout_seconds,
            max_retries=1,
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

        request = {
            "model": self.settings.groq_model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": max_output_tokens,
        }

        if response_format == "json":
            request["response_format"] = {"type": "json_object"}

        start = perf_counter()

        response = await self.client.chat.completions.create(**request)

        latency = int((perf_counter() - start) * 1000)
        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("Groq returned an empty response.")

        usage = response.usage

        return GenerationResult(
            content=content,
            provider="groq",
            model=self.settings.groq_model,
            input_tokens=usage.prompt_tokens if usage else 0,
            output_tokens=usage.completion_tokens if usage else 0,
            latency_ms=latency,
        )

    async def close(self) -> None:
        await self.client.close()