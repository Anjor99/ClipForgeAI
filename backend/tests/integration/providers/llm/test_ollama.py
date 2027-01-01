import asyncio

from clipforge.infrastructure.providers.llm.ollama import OllamaProvider


async def main():
    provider = OllamaProvider()

    response = await provider.generate(
        system_prompt="You are a research assistant. Be precise.",
        prompt=(
            "Explain how an AI agent differs from a traditional "
            "LLM chatbot in three concise points."
        ),
    )

    print("\n--- OLLAMA RESPONSE ---\n")
    print(response)


if __name__ == "__main__":
    asyncio.run(main())