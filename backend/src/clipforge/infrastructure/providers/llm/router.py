import asyncio
from dataclasses import dataclass, field
from enum import Enum

from clipforge.core.config import get_settings
from clipforge.infrastructure.providers.llm.base import (
    GenerationResult,
    LLMProvider,
)
from clipforge.infrastructure.providers.llm.groq import GroqProvider
from clipforge.infrastructure.providers.llm.ollama import OllamaProvider


class TaskComplexity(str, Enum):
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"


@dataclass
class JobUsage:
    groq_calls: int = 0
    groq_tokens: int = 0


@dataclass
class RoutingDecision:
    provider: str
    reason: str


@dataclass
class ModelRouter:

    ollama: LLMProvider = field(default_factory=OllamaProvider)
    groq: LLMProvider | None = None

    def __post_init__(self):
        self.settings = get_settings()
        self._usage: dict[str, JobUsage] = {}
        self._lock = asyncio.Lock()

        if self.settings.groq_enabled:
            try:
                self.groq = GroqProvider()
            except (ValueError, RuntimeError):
                self.groq = None

    def _get_usage(self, job_id: str) -> JobUsage:
        return self._usage.setdefault(job_id, JobUsage())

    def _groq_available(self, job_id: str) -> bool:
        if not self.groq:
            return False

        usage = self._get_usage(job_id)

        return (
            usage.groq_calls < self.settings.groq_max_calls_per_job
            and usage.groq_tokens < self.settings.groq_max_tokens_per_job
        )

    async def _call_groq(
        self,
        job_id: str,
        prompt: str,
        system_prompt: str | None,
        response_format: str | None,
    ) -> GenerationResult:

        async with self._lock:
            if not self._groq_available(job_id):
                raise RuntimeError(
                    "Groq is unavailable or the job usage budget is exhausted."
                )

            usage = self._get_usage(job_id)
            usage.groq_calls += 1

        try:
            result = await self.groq.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                response_format=response_format,
                max_output_tokens=2048,
            )

        except Exception:
            async with self._lock:
                self._get_usage(job_id).groq_calls -= 1
            raise

        async with self._lock:
            usage = self._get_usage(job_id)
            usage.groq_tokens += (
                result.input_tokens + result.output_tokens
            )

        return result

    async def generate(
        self,
        job_id: str,
        prompt: str,
        system_prompt: str | None = None,
        response_format: str | None = None,
        complexity: TaskComplexity = TaskComplexity.MODERATE,
        validation_failed: bool = False,
    ) -> GenerationResult:

        decision = RoutingDecision(
            provider="ollama",
            reason="Default local inference.",
        )

        if complexity == TaskComplexity.COMPLEX:
            decision = RoutingDecision(
                provider="groq",
                reason="Task explicitly classified as complex.",
            )

        elif validation_failed:
            decision = RoutingDecision(
                provider="groq",
                reason="Local output failed validation.",
            )

        if decision.provider == "groq":
            if self._groq_available(job_id):
                return await self._call_groq(
                    job_id,
                    prompt,
                    system_prompt,
                    response_format,
                )

            decision = RoutingDecision(
                provider="ollama",
                reason="Groq unavailable or budget exhausted; using local model.",
            )

        try:
            return await self.ollama.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                response_format=response_format,
            )

        except Exception:
            if self._groq_available(job_id):
                return await self._call_groq(
                    job_id,
                    prompt,
                    system_prompt,
                    response_format,
                )

            raise

    def get_job_usage(self, job_id: str) -> JobUsage:
        return self._get_usage(job_id)

    async def close(self) -> None:
        await self.ollama.close()

        if self.groq:
            await self.groq.close()