# weather_server.py
import argparse
from mcp.server.fastmcp import FastMCP
import httpx

mcp = FastMCP("weather-demo")

# Minimal WMO weather code → text
WMO_CODE = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Rain showers (slight)",
    81: "Rain showers (moderate)",
    82: "Rain showers (violent)",
    85: "Snow showers (slight)",
    86: "Snow showers (heavy)",
    95: "Thunderstorm",
    96: "Thunderstorm w/ slight hail",
    99: "Thunderstorm w/ heavy hail",
}

def c_to_f(c):
    return round(c * 9/5 + 32, 1)

@mcp.tool()
def get_realtime_weather(city: str) -> str:
    """
    Live weather via Open-Meteo.
    Returns current temp/condition/wind and today's high/low for the given city.
    """
    try:
        # 1) Geocode the city -> lat/lon
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        g = httpx.get(
            geo_url,
            params={"name": city, "count": 1, "language": "en", "format": "json"},
            timeout=10,
        )
        g.raise_for_status()
        data = g.json()
        results = data.get("results") or []
        if not results:
            return f"City '{city}' not found."

        loc = results[0]
        lat, lon = loc["latitude"], loc["longitude"]
        name = loc.get("name", city)
        admin1 = loc.get("admin1") or ""
        country = loc.get("country") or ""

        # 2) Fetch forecast
        wx_url = "https://api.open-meteo.com/v1/forecast"
        w = httpx.get(
            wx_url,
            params={
                "latitude": lat,
                "longitude": lon,
                "timezone": "auto",
                "current": "temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m",
                "daily": "temperature_2m_max,temperature_2m_min",
            },
            timeout=10,
        )
        w.raise_for_status()
        j = w.json()

        current = j.get("current", {})
        daily = j.get("daily", {})

        t_c = current.get("temperature_2m")
        wind_kmh = current.get("wind_speed_10m")
        code = int(current.get("weather_code", -1))
        cond = WMO_CODE.get(code, f"WMO code {code}")

        tmax_c = None
        tmin_c = None
        tmax_list = daily.get("temperature_2m_max") or []
        tmin_list = daily.get("temperature_2m_min") or []
        if tmax_list:
            tmax_c = tmax_list[0]
        if tmin_list:
            tmin_c = tmin_list[0]

        # Build a friendly line with both °C and °F
        parts = []
        header = f"{name}, {admin1+', ' if admin1 else ''}{country}".strip().strip(", ")
        parts.append(header)

        if t_c is not None:
            parts.append(f"Now: {round(t_c,1)}°C/{c_to_f(t_c)}°F, {cond}")
        else:
            parts.append(f"Now: {cond}")

        if wind_kmh is not None:
            parts.append(f"Wind: {round(wind_kmh,1)} km/h")

        if tmax_c is not None and tmin_c is not None:
            parts.append(
                f"Today H/L: {round(tmax_c,1)}°C/{c_to_f(tmax_c)}°F"
                f" / {round(tmin_c,1)}°C/{c_to_f(tmin_c)}°F"
            )

        return " | ".join(parts)

    except httpx.HTTPError as e:
        return f"Network error fetching weather for '{city}': {e}"
    except Exception as e:
        return f"Unexpected error: {e}"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stdio", action="store_true", help="Run via STDIO")
    ap.add_argument("--sse", action="store_true", help="Run via HTTP/SSE")
    args = ap.parse_args()

    if args.sse:
        # Uses default bind: http://127.0.0.1:8000/sse on many builds
        mcp.run(transport="sse")
    else:
        mcp.run(transport="stdio")