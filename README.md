Excellent 👍 — here’s your **fully updated `README.md`**
✅ includes both **Sequential (one-by-one)** and **Parallel (both at once)** modes
✅ explains ports, client changes, and diagrams clearly for your workshop

---

# 📘 **README.md — MCP Weather Demo (Mock vs Realtime)**

### 🚀 Overview

This project demonstrates the **Model Context Protocol (MCP)** using two different servers and transport modes (STDIO and HTTP/SSE):

* 🟢 `weather_server.py` → **Mock / Non-Realtime Weather**
* 🔵 `realtime_weather_server.py` → **Live Weather via Open-Meteo API**

Both expose MCP tools that can be discovered and invoked by clients:

* `get_weather` → static local data
* `get_realtime_weather` → dynamic, API-based data

You’ll learn:

* How MCP servers expose tools using `@mcp.tool()`
* How clients invoke tools via STDIO or HTTP (SSE)
* How to compare local vs live API integration

---

## 📁 Folder Structure

```
MCP_MCP_TOOLS_vs_SERVER_TOOL/
├── weather_server.py               # Mock server (non-realtime)
├── realtime_weather_server.py      # Live weather (Open-Meteo API)
├── client_stdio.py                 # Local STDIO client (spawns server)
├── client_http.py                  # HTTP/SSE client (connects to running server)
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

```bash
python -m venv .venv
. .venv/Scripts/activate      # Windows
# or source .venv/bin/activate (Linux/macOS)

pip install -r requirements.txt
```

**Dependencies include**

* `mcp==1.19.0`
* `httpx` (for API calls)
* `anyio`, `pydantic`, etc.

---

# 🧩 How to Run the Demos

You can run the demo in **two ways** depending on your goal.

---

## 🅰️ Option 1 — Sequential Mode (Recommended for Training / Slides)

In this mode, you run one server at a time (default port 8000).

### 1️⃣ Run Mock Server (Non-Realtime)

#### Terminal 1

```bash
python weather_server.py --sse
```

#### Terminal 2

```bash
python client_http.py
```

🪄 Example Output

```
HTTP/SSE tools: ['get_weather']
[ok] get_weather({'city': 'Atlanta'}) -> Sunny, 28°C
```

Stop this server (`Ctrl + C`) after viewing the output.

---

### 2️⃣ Run Realtime Server (Live via Open-Meteo)

#### Terminal 1

```bash
python realtime_weather_server.py --sse
```

#### Terminal 2

```bash
python client_http.py
```

🪄 Example Output

```
HTTP/SSE tools: ['get_weather', 'get_realtime_weather']
[ok] get_realtime_weather({'city': 'Atlanta'}) -> Atlanta, Georgia, United States | Now: 27.8°C/82°F, Partly cloudy | Wind: 10.2 km/h | Today H/L: 30°C/86°F / 21°C/70°F
```

✅ **Best for Demos:** simple, predictable, no port changes.

---

## 🅱️ Option 2 — Parallel Mode (Advanced Comparison)

If you want to run **both servers at once** and connect to both in one client session:

### 1️⃣ Update Ports

Edit bottom of `realtime_weather_server.py`:

```python
if args.sse:
    mcp.run(transport={"type": "sse", "host": "127.0.0.1", "port": 8080})
else:
    mcp.run(transport="stdio")
```

Keep `weather_server.py` default (port 8000).

---

### 2️⃣ Run Both Servers

#### Terminal 1 — Mock Server

```bash
python weather_server.py --sse
```

#### Terminal 2 — Realtime Server

```bash
python realtime_weather_server.py --sse
```

---

### 3️⃣ Update Client (optional)

Edit `client_http.py` if you want to call both:

```python
SERVER_MOCK = "http://127.0.0.1:8000/sse"
SERVER_REAL = "http://127.0.0.1:8080/sse"
```

Then connect to both servers and print side-by-side results.

---

### 4️⃣ Run Client

```bash
python client_http.py
```

🪄 Output

```
HTTP/SSE tools from mock server: ['get_weather']
[ok] get_weather({'city': 'Atlanta'}) -> Sunny, 28°C

HTTP/SSE tools from realtime server: ['get_realtime_weather']
[ok] get_realtime_weather({'city': 'Atlanta'}) -> Atlanta, Georgia, United States | Now: 28.1°C/82.6°F, Clear sky | Wind: 9.3 km/h | Today H/L: 30°C/86°F / 20°C/68°F
```

✅ **Best for Hands-on Workshops:** compare static vs dynamic MCP tools live.

---

# 🌤️ Visual Overview

### 🧩 Sequential Mode (Simpler)

```
client_http.py ──→ weather_server.py (mock)
          └─────→ realtime_weather_server.py (realtime)
(run one at a time on port 8000)
```

### ⚙️ Parallel Mode (Advanced)

```
          ┌─────────────── Port 8000 ────────────────┐
client_http.py ──→ weather_server.py (mock)
          └─────────────── Port 8080 ────────────────┘
                 └→ realtime_weather_server.py (realtime)
```

---

# 🧠 Key Differences

| Aspect            | `weather_server.py`  | `realtime_weather_server.py` |
| ----------------- | -------------------- | ---------------------------- |
| Tool              | `get_weather`        | `get_realtime_weather`       |
| Data Source       | Static local dict    | Open-Meteo API               |
| Requires Internet | ❌                    | ✅                            |
| Port              | 8000                 | 8080 (if changed)            |
| Use Case          | Quick static testing | Realistic live API demo      |

---

# 🧩 Transport Comparison

| Mode  | Transport                     | Description                    | Used In           |
| ----- | ----------------------------- | ------------------------------ | ----------------- |
| STDIO | Local process pipes           | Host spawns MCP server locally | `client_stdio.py` |
| SSE   | HTTP over port (event stream) | Remote-style connection        | `client_http.py`  |

---

# ✅ Tested Versions

| Component | Version    |
| --------- | ---------- |
| Python    | 3.12       |
| MCP SDK   | 1.19.0     |
| httpx     | 0.28.1     |
| OS        | Windows 11 |

---

# 📚 References

* [Model Context Protocol Docs](https://modelcontextprotocol.io)
* [MCP SDK on PyPI](https://pypi.org/project/mcp/)
* [Open-Meteo API (Free)](https://open-meteo.com/)

---

Would you like me to generate a **visual PNG diagram** (STDIO vs SSE, Mock vs Realtime) to include in your README or workshop slides next? It will clearly show both servers and ports (8000 vs 8080) for side-by-side comparison.
