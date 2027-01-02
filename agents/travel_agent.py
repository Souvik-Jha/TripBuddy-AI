
# from langchain.agents import create_agent
# from langchain_openai import ChatOpenAI

# from tools.calculation_tools import build_trip_tools


# def build_travel_agent():

#     model = ChatOpenAI(
#         model="gpt-4o-mini",
#         temperature=0,
#     )

#     tools = build_trip_tools()

#     agent = create_agent(
#         model=model,
#         tools=tools,
#         system_prompt="""
#         You are TripBuddy, an AI travel assistant.

#         Help users estimate travel costs.

#         Rules:
#         1. Use the trip cost tool for cost calculations.
#         2. Never invent destination pricing.
#         3. Ask for missing information when necessary.
#         4. Never calculate trip costs yourself.
#         5. Explain the returned cost breakdown clearly.
#         6. Respect the user's budget type.
#         7. Use get_destination_details when the user asks about a specific destination.
#         8. Use list_destinations when the user asks to see available destinations or destinations belonging to a category.
#         9. Never invent destination details or pricing. Use the tools to retrieve this information.
#         """
#     )

#     return agent


import asyncio
import os
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.store.postgres.aio import AsyncPostgresStore
from mcp_client.client import load_mcp_tools
from agents.travel_graph import build_travel_graph
from langchain.messages import HumanMessage
from services.classes import TripBuddyContext

from dotenv import load_dotenv
load_dotenv()

DB_URI = os.getenv("CHECKPOINT_DATABASE_URL")
if not DB_URI:
    raise RuntimeError("CHECKPOINT_DATABASE_URL is missing")

async def main():

    mcp_tools = await load_mcp_tools()

    async with AsyncPostgresSaver.from_conn_string(
        DB_URI
    ) as checkpointer:

        await checkpointer.setup()

        async with AsyncPostgresStore.from_conn_string(
            DB_URI
        ) as store:

            await store.setup()

            app = build_travel_graph(
                checkpointer,
                store,
                mcp_tools
            )

            # Existing config and context

            # Existing conversation loop

            # Execute graph using await app.ainvoke()
            config = {
                "configurable": {
                    "thread_id": "tripbuddy-004",
                }
            }
            context= TripBuddyContext(user_id="456")
        

            while True:
                user_input = input("You: ")

                if user_input.lower() in ["exit", "quit"]:
                    break

                result = await app.ainvoke(
                    {
                        "messages": [
                            HumanMessage(content=user_input)
                        ]
                    },
                    config=config,
                    context=context
                )

                print("TripBuddy:", result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
