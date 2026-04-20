# mcp-google-trends-tw

## Overview

MCP (Model Context Protocol) server exposing Taiwan-oriented Google Trends tools via **pytrends** (no API keys).

## Setup

```bash
uv sync
```

## Run

```bash
uv run python mcp_server.py
# or
uv run mcp-google-trends-tw
```

## Test

```bash
# Optional live smoke test (suggestions)
uv run python scripts/auth/test_connection.py

# Unit tests (mocked)
uv run python tests/test_all_tools.py
```

## Architecture

```
stdio (JSON-RPC 2.0)
  → mcp_server.py (entry point, side-effect imports trigger tool registration)
    → app.py (FastMCP singleton)
      → tools/google_trends_tools.py (@mcp.tool() decorated functions)
        → connectors/pytrends_client.py (TaiwanTrendReq + helpers)
          → config/settings.py (TW defaults, optional env overrides)
```

### Key patterns

- **Singleton**: `app.py` creates the `FastMCP` instance, imported everywhere
- **Decorator registration**: `@mcp.tool()` with Pydantic `Field()` for typed parameters
- **Side-effect imports**: `mcp_server.py` imports `tools.google_trends_tools` to register tools
- **Connector**: `TaiwanTrendReq` subclasses `TrendReq` to pass `tz` into daily/realtime endpoints

### Adding a new tool

1. Add `def` in `tools/google_trends_tools.py` (or a new module + import in `mcp_server.py`)
2. Use `get_taiwan_client()` and return `dict` with `status` / `data` / `error`
3. Add a mocked test in `tests/test_google_trends_tools.py`

### Code conventions

- English for code, docstrings, and tool descriptions
- Use connector helpers — keep raw HTTP inside pytrends
- All tools return `dict`
- Use `Pydantic Field()` for parameter descriptions and defaults
