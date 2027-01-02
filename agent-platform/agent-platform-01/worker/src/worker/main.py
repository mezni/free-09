import asyncio

from worker.agents.copilot_agent import CopilotAgent


async def main():
    agent = CopilotAgent()

    try:
        await agent.start()

        result = await agent.execute(
            prompt="Explain the purpose of an Agent Platform in 3 sentences.",
            instructions="You are a technical assistant. Be concise.",
            model="auto",
        )

        print("\nCOPILOT RESPONSE:")
        print(result)

    finally:
        await agent.stop()


if __name__ == "__main__":
    asyncio.run(main())
