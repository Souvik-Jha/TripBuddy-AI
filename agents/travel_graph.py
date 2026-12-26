from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_openai import ChatOpenAI
from tools.calculation_tools import build_trip_tools
from langgraph.checkpoint.memory import InMemorySaver
from langchain.messages import SystemMessage

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
)
tools = build_trip_tools()
model_with_tools = llm.bind_tools(tools)
# checkpointer = InMemorySaver()
tool_node = ToolNode(tools)

def agent_node(state: MessagesState):
    system_message = SystemMessage(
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
        """
    )

    response = model_with_tools.invoke(
        [system_message] + state["messages"]
    )

    return {"messages": [response]}



def build_travel_graph(checkpointer=None):

    graph = StateGraph(MessagesState)

    graph.add_edge(START, "agent")
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.add_conditional_edges("agent",tools_condition,)
    graph.add_edge("tools", "agent")
    app = graph.compile(
        checkpointer=checkpointer
    )
    return app