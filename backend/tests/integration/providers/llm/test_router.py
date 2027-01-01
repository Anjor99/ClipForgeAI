import asyncio

from clipforge.infrastructure.providers.llm.router import (
    ModelRouter,
    TaskComplexity,
)


async def main():
    router = ModelRouter()

    try:
        # Normal task: should use Ollama.
        local_result = await router.generate(
            job_id="clipforge-first-video",
            prompt="Explain RAG in three concise points.",
            complexity=TaskComplexity.SIMPLE,
        )

        print("\n--- LOCAL ROUTING ---")
        print("Provider:", local_result.provider)
        print("Model:", local_result.model)
        print("Response:", local_result.content)

        # Difficult task: eligible for Groq.
        complex_result = await router.generate(
            job_id="clipforge-first-video",
            prompt=(
                "Analyze the limitations of autonomous AI agents "
                "in production systems. Explain failure modes, "
                "mitigations, and trade-offs."
            ),
            complexity=TaskComplexity.COMPLEX,
        )

        print("\n--- COMPLEX TASK ROUTING ---")
        print("Provider:", complex_result.provider)
        print("Model:", complex_result.model)
        print("Response:", complex_result.content)

        usage = router.get_job_usage("clipforge-first-video")

        print("\n--- GROQ USAGE ---")
        print("Calls:", usage.groq_calls)
        print("Tokens:", usage.groq_tokens)

    finally:
        await router.close()


if __name__ == "__main__":
    asyncio.run(main())