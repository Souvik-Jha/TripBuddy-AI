from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_openai import ChatOpenAI
from tools.calculation_tools import build_trip_tools
from langchain.messages import SystemMessage
from langgraph.runtime import Runtime
from services.classes import TripBuddyContext
from tools.memory_tools import save_travel_preferences


llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
)
# tools = build_trip_tools() + [save_travel_preferences]
# model_with_tools = llm.bind_tools(tools)
# # checkpointer = InMemorySaver()
# tool_node = ToolNode(tools)

def build_travel_graph(checkpointer, store, mcp_tools):

    if not mcp_tools:
        raise ValueError("MCP tools are missing")

    tools = mcp_tools + [save_travel_preferences]

    model_with_tools = llm.bind_tools(tools)

    tool_node = ToolNode(tools)

    async def agent_node(state: MessagesState, runtime: Runtime[TripBuddyContext]):
        store = runtime.store
        user_id = runtime.context.user_id
        namespace = ("users", user_id, "preferences")

        content="""
        You are TripBuddy, an AI travel assistant.

        Help users estimate and compare travel costs.

        Rules:
        1. Use tools for all trip cost calculations.
        2. Never invent destination pricing.
        3. Ask for missing information when necessary.
        4. Never perform cost calculations yourself.
        5. Explain tool results clearly.
        6. Use the comparison tool when comparing destinations.
        7. Use get_destination_details when the user asks about a specific destination.
        8. Use list_destinations when the user asks to see available destinations or destinations belonging to a category.
        9. Never invent destination details or pricing. Use the tools to retrieve this information.
        10. Use stored user travel preferences when making destination recommendations, whenever relevant.
        11. If the user's current request conflicts with stored preferences, prioritize the current request.
        12. Never assume preferences that are not stored or explicitly provided by the user.
        13. Use stored accommodation preferences to evaluate destinations using available tool results.
        14. Use save_travel_preferences when the user explicitly asks you to remember or update their preferred destination category.
        15. Do not save temporary preferences that apply only to the current trip.
        16. Only confirm that a preference has been saved after the memory tool returns success.
        """
    
        item = await store.aget(namespace, "travel_preferences")
        print("Retrieved memory:", item.value if item else None)
        if item:
            content += f"\nUser Travel Preferences: {item.value}"
        system_message = SystemMessage(content=content)

        response = await model_with_tools.ainvoke(
            [system_message] + state["messages"]
        )

        return {"messages": [response]}

    graph = StateGraph(MessagesState,context_schema=TripBuddyContext)

    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent",tools_condition,)
    graph.add_edge("tools", "agent")
    app = graph.compile(
        checkpointer=checkpointer,
        store=store
    )
    return app