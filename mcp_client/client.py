
import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient


PROJECT_ROOT = Path(__file__).resolve().parent.parent


async def load_mcp_tools():

    client = MultiServerMCPClient({
        "travel": {
            "url": "http://127.0.0.1:8000/mcp",
            "transport": "streamable_http",
        }
        # {
        #     "command": sys.executable,
        #     "args": ["-m", "mcp_server.server"],
        #     "transport": "stdio",
        #     "cwd": str(PROJECT_ROOT),
        # }
    })

    tools = await client.get_tools()

    return tools
