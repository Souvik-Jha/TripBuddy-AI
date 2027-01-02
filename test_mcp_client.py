import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = StdioServerParameters(
    command=sys.executable,
    args=["-m", "mcp_server.server"],
    cwd=str(Path(__file__).resolve().parent),
)

def title(text: str) -> None:
    print(f"\n{'─' * 70}\n{text}\n{'─' * 70}")



async def main() -> None:
    # 1. Start the server as a subprocess and connect to its stdin/stdout
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:

            # 2. Handshake: must happen before any other call
            title("2. HANDSHAKE  session.initialize()")
            init = await session.initialize()
            print("server name     :", init.serverInfo.name)
            print("protocol version:", init.protocolVersion)
            caps = init.capabilities
            print("server offers   :", [c for c in ("tools", "resources", "prompts") if getattr(caps, c)])

            # 3. Tool discovery: this is exactly what the LLM will be shown
            title("3. TOOL DISCOVERY  session.list_tools()")
            tools = (await session.list_tools()).tools
            for t in tools:
                print(f"\n• {t.name}")
                print("  description:", (t.description or "").strip().splitlines()[0])
                print("  inputs     :", json.dumps(t.inputSchema.get("properties", {}), ensure_ascii=False)[:160], "...")

            # 4. Tool invocation
            title("4. TOOL CALL  session.call_tool('estimate_trip_cost_tool', {...})")
            args = {
                "place": "Goa",
                "people": 4,
                "nights": 3,
                "budget": 15000,
                "budget_type": "per_person",
            }
            print("arguments:", args)
            result = await session.call_tool("estimate_trip_cost_tool", args)
            print("isError  :", result.isError)
            print("result   :", result.content[0].text)

            # 5. A validation error: people must be between 1 and 20
            title("5. VALIDATION ERROR  people = 0")
            bad = await session.call_tool("estimate_trip_cost_tool", {**args, "people": 0})
            print("isError  :", bad.isError)
            print("message  :", bad.content[0].text[:200])

            # 6. Resources: read-only data at a URI
            title("6. RESOURCES  list_resources() / read_resource(uri)")
            for r in (await session.list_resources()).resources:
                print("resource         :", r.uri, "-", r.description)
            for rt in (await session.list_resource_templates()).resourceTemplates:
                print("resource template:", rt.uriTemplate, "-", rt.description)
            rules = json.loads((await session.read_resource("travel://pricing-rules")).contents[0].text)
            print(f"\ntravel://pricing-rules → {len(rules)} rules, first one:", rules)
            

            # 7. Prompts: ready-made messages the user picks
            title("7. PROMPTS  list_prompts() / get_prompt(name, args)")
            for p in (await session.list_prompts()).prompts:
                print("prompt:", p.name, [a.name for a in (p.arguments or [])])
            rendered = await session.get_prompt(
                "plan_trip", {"place": "Goa", "people": "4", "nights": "3", "budget_per_person": "12000"}
            )
            print("\nrendered message:", rendered.messages[0].content.text)

    print("\nDone. The server stopped when the session closed.")


if __name__ == "__main__":
    asyncio.run(main())
