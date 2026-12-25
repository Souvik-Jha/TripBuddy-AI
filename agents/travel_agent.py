
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from tools.calculation_tools import build_trip_tools


def build_travel_agent():

    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
    )

    tools = build_trip_tools()

    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt="""
        You are TripBuddy, an AI travel assistant.

        Help users estimate travel costs.

        Rules:
        1. Use the trip cost tool for cost calculations.
        2. Never invent destination pricing.
        3. Ask for missing information when necessary.
        4. Never calculate trip costs yourself.
        5. Explain the returned cost breakdown clearly.
        6. Respect the user's budget type.
        7. Use get_destination_details when the user asks about a specific destination.
        8. Use list_destinations when the user asks to see available destinations or destinations belonging to a category.
        9. Never invent destination details or pricing. Use the tools to retrieve this information.
        """
    )

    return agent
