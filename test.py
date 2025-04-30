import asyncio
from fastmcp import Client
from fastmcp.client.transports import SSETransport

async def main():
    # SSE 服务默认挂载在 /mcp（也有可能是 /sse，视 mcp.settings 而定）
    url = "http://172.16.8.38:9002/sse"
    async with Client(SSETransport(url)) as client:
        res = await client.call_tool("basic_info", {"identifier":"古簡蝸"})
        print(res)

if __name__ == "__main__":
    asyncio.run(main())
