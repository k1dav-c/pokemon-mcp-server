import asyncio
import os
from fastmcp import Client
from fastmcp.client.transports import SSETransport

async def main():
    url = os.environ.get("POKEMON_MCP_URL", "http://localhost:8001/sse")
    async with Client(SSETransport(url)) as client:
        res = await client.call_tool("GetBasicInfoTool", {"identifier":"古簡蝸"})
        print(res)

if __name__ == "__main__":
    asyncio.run(main())
