import argparse
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather-demo")

@mcp.tool()
def get_weather(city: str) -> str:
    """Return mock weather for a city (same logic for all transports)."""
    data = {
        "Atlanta": "Sunny, 28°C",
        "New York": "Cloudy, 22°C",
        "Miami": "Rainy, 30°C",
        "Dallas": "Clear Sky, 27°C",
    }
    return data.get(city, "City not found!")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stdio", action="store_true", help="Run via STDIO")
    ap.add_argument("--sse", action="store_true", help="Run via HTTP/SSE")
    args = ap.parse_args()

    if args.sse:
        # Your SDK’s run() likely expects just the transport string here.
        # It will bind to defaults: 127.0.0.1:8000 with SSE at /sse.
        mcp.run(transport="sse")
        # If your build supports kwargs later, the doc pattern is:
        # mcp.run(transport="sse", host="127.0.0.1", port=8000)
    else:
        mcp.run(transport="stdio")
