import asyncio
import os
import json
import logging
from dotenv import load_dotenv

# Load env variables first
load_dotenv()

from fastmcp.client import Client
from fastmcp.client.transports import StreamableHttpTransport

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("list_tools")

MCP_ENDPOINT = "https://agent-arena-623774504237.asia-southeast1.run.app/mcp"
ID_TOKEN = os.environ.get("ID_TOKEN", "")

async def main():
    print(f"ID_TOKEN length: {len(ID_TOKEN) if ID_TOKEN else 0}")
    if not ID_TOKEN:
        print("Error: ID_TOKEN is empty!")
        return
    transport = StreamableHttpTransport(url=MCP_ENDPOINT)
    async with Client(transport, name="arena-agent-client") as c:
        print("Connected to MCP server. Listing tools...")
        tools = await c.list_tools()
        tools_list = []
        for tool in tools:
            tool_info = {
                "name": tool.name,
                "description": tool.description,
                "inputSchema": tool.inputSchema
            }
            tools_list.append(tool_info)
            
        # Write tools to a json file in the artifacts directory
        output_path = os.path.join(r"C:\Users\Dhanuja\.gemini\antigravity-ide\brain\8ce79904-f4d0-4a96-a36a-e68f12407398", "arena_tools.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(tools_list, f, indent=2)
        print(f"Successfully wrote tools to {output_path}")

if __name__ == "__main__":
    asyncio.run(main())
