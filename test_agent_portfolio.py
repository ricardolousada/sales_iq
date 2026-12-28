import asyncio
from agents import Runner
from agent import sales_agent


async def main():
    result = await Runner.run(
        sales_agent,
        """
        Do not research any company.
        Do not use web search.

        Use the search_service_portfolio tool exactly once.
        Search for: AI automation and intelligent assistants.

        Summarise only the portfolio information returned by the tool.
        """,
        context={
            "portfolio_company_id": "it_4_all"
        },
        max_turns=5
    )

    print("\n--- AGENT PORTFOLIO TEST ---\n")
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())