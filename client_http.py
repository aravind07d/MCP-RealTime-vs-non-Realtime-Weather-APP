import asyncio
from contextlib import AsyncExitStack
from mcp import ClientSession
from mcp.client.sse import sse_client

SERVER_URL = "http://127.0.0.1:8000/sse"  # default SSE bind for your server
CITY = "Atlanta"

async def call_if_available(session: ClientSession, tool_name: str, args: dict):
    tools = (await session.list_tools()).tools
    names = {t.name for t in tools}
    if tool_name not in names:
        print(f"[skip] Tool '{tool_name}' not exposed by server.")
        return
    res = await session.call_tool(tool_name, args)
    text = res.content[0].text if res.content else str(res)
    print(f"[ok] {tool_name}({args}) -> {text}")

async def main():
    async with AsyncExitStack() as stack:
        read, write = await stack.enter_async_context(sse_client(SERVER_URL))
        session = await stack.enter_async_context(ClientSession(read, write))
        await session.initialize()

        # Show tools on the server
        tools = (await session.list_tools()).tools
        print("Tools exposed by server:", [t.name for t in tools])

        # 1) Mock/non-realtime (if present)
        await call_if_available(session, "get_weather", {"city": CITY})

        # 2) Realtime weather (Open-Meteo)
        await call_if_available(session, "get_realtime_weather", {"city": CITY})

if __name__ == "__main__":
    asyncio.run(main())