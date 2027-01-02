
import asyncio

from mcp_client.client import load_mcp_tools


async def main():

    # 1. Discover MCP tools
    tools = await load_mcp_tools()

    print("\nAvailable MCP tools:")

    for tool in tools:
        print(f"\nName: {tool.name}")
        print(f"Description: {tool.description}")
        print(f"Type: {type(tool).__name__}")

    # 2. Create a tool mapping
    tool_map = {tool.name: tool for tool in tools}

    # 3. Select the required tool
    estimate_tool = tool_map.get("estimate_trip_cost_tool")

    if estimate_tool is None:
        print("Required tool not found.")
        return

    # 4. Prepare arguments
    args = {
        "place": "Goa",
        "people": 4,
        "nights": 3,
        "budget": 15000,
        "budget_type": "per_person",
    }

    # 5. Execute the MCP tool
    result = await estimate_tool.ainvoke(args)

    print("\nArguments:", args)
    print("\nTool response:", result)
    print("\nResponse type:", type(result).__name__)


if __name__ == "__main__":
    asyncio.run(main())
