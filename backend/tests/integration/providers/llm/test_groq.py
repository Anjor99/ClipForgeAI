import asyncio

from clipforge.infrastructure.providers.llm.groq import GroqProvider


async def main():
    provider = GroqProvider()

    try:
        response = await provider.generate(
            system_prompt=(
                "You are an AI research assistant. "
                "Give accurate, concise explanations."
            ),
            prompt=(
                "Explain the difference between an AI agent "
                "and a traditional LLM chatbot in three points."
            ),
        )

        print("\n--- GROQ RESPONSE ---\n")
        print(response)

    finally:
        await provider.close()


if __name__ == "__main__":
    asyncio.run(main())