# MCP Google Trends Taiwan

[![PyPI version](https://img.shields.io/pypi/v/mcp-google-trends-tw)](https://pypi.org/project/mcp-google-trends-tw/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-google-trends-tw)](https://pypi.org/project/mcp-google-trends-tw/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-google-trends-tw)](https://github.com/asgard-ai-platform/mcp-google-trends-tw/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-google-trends-tw)](https://github.com/asgard-ai-platform/mcp-google-trends-tw/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-google-trends-tw)](https://github.com/asgard-ai-platform/mcp-google-trends-tw/commits/main)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)

[繁體中文](README.zh-TW.md)

An MCP server for **Taiwan-oriented Google Trends** queries, exposing pytrends-based tools over [Model Context Protocol (MCP)](https://modelcontextprotocol.io/).

## What This Does

- **Five MCP tools** — daily trends, realtime trends, interest over time, interest by region, and keyword suggestions
- **stdio JSON-RPC 2.0** — standard MCP transport protocol
- **`@mcp.tool()` decorator** — typed tool registration with consistent `{status, data|error}` responses
- **Taiwan-first defaults** — defaults to `geo=TW` and Taiwan-oriented pytrends client settings
- **No API keys required** — uses the unofficial pytrends client against Google's public Trends surface
- **Built-in error shaping** — wraps rate limits and upstream errors into structured MCP responses

## Quick Start

### Install

This package is not yet published on PyPI, so the commands below install directly from GitHub.

**Requirements**

- Python `3.10+`
- One of: `uv` (recommended) or `pip`
- Network access to Google Trends

#### Option 1 — `uvx` (no install, runs on demand)

```bash
uvx --from git+https://github.com/asgard-ai-platform/mcp-google-trends-tw.git mcp-google-trends-tw
```

#### Option 2 — `pip` / `uv pip`

```bash
pip install git+https://github.com/asgard-ai-platform/mcp-google-trends-tw.git
# or
uv pip install git+https://github.com/asgard-ai-platform/mcp-google-trends-tw.git
```

After install, the `mcp-google-trends-tw` console script is available.

#### Option 3 — From source

```bash
git clone https://github.com/asgard-ai-platform/mcp-google-trends-tw.git
cd mcp-google-trends-tw
uv sync
uv run mcp-google-trends-tw
```

The server speaks MCP over stdio. Add it to your client of choice:

### Use with Claude Code

Add to your project's `.mcp.json`:

```json
{
  "mcpServers": {
    "google-trends-tw": {
      "command": "uv",
      "args": ["run", "mcp-google-trends-tw"],
      "cwd": "${PWD}",
      "env": {
        "PYTHONPATH": "${PWD}",
        "GOOGLE_TRENDS_HL": "zh-TW",
        "GOOGLE_TRENDS_TZ": "-480"
      }
    }
  }
}
```

### Use with Claude Desktop

`~/Library/Application Support/Claude/claude_desktop_config.json` (macOS)
or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "google-trends-tw": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/asgard-ai-platform/mcp-google-trends-tw.git", "mcp-google-trends-tw"],
      "env": {
        "GOOGLE_TRENDS_HL": "zh-TW",
        "GOOGLE_TRENDS_TZ": "-480"
      }
    }
  }
}
```

### Use with Cursor

`~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "google-trends-tw": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/asgard-ai-platform/mcp-google-trends-tw.git", "mcp-google-trends-tw"],
      "env": {
        "GOOGLE_TRENDS_HL": "zh-TW",
        "GOOGLE_TRENDS_TZ": "-480"
      }
    }
  }
}
```

### Environment Variables

| Variable | Effect |
|---|---|
| `GOOGLE_TRENDS_HL` | UI / response language passed to pytrends (default Taiwan-oriented locale). |
| `GOOGLE_TRENDS_TZ` | Timezone offset passed to pytrends. |
| `PYTRENDS_TIMEOUT_CONNECT` | Connect timeout override. |
| `PYTRENDS_TIMEOUT_READ` | Read timeout override. |

MCP servers are launched by the MCP client, not by your shell — exporting a variable in `~/.zshrc` or `~/.bashrc` **will not** reach the server. Put variables in the client config's `env` block and restart the client after editing.

## Tools (5)

| Tool | Description |
|---|---|
| `tw_daily_trending_searches` | Get Google's daily trending searches for Taiwan (or another `geo`). Returns ranked queries for the day. |
| `tw_realtime_trending_searches` | Get realtime trending stories for Taiwan (or another `geo`) with optional `category` and `count`. |
| `tw_interest_over_time` | Compare up to five keywords over a timeframe such as `now 7-d`, `today 3-m`, or `today 5-y`. |
| `tw_interest_by_region` | Break down keyword interest by sub-region within Taiwan (or another `geo`) with optional resolution and low-volume handling. |
| `tw_keyword_suggestions` | Get Google Trends topic / keyword suggestions for refining a query. |

## Example Tool Usage

> **You:** What are today's trending searches in Taiwan?

**AI call:** `google-trends-tw - tw_daily_trending_searches (MCP)()`

```json
{
  "status": "ok",
  "geo": "TW",
  "data": {
    "ranked_queries": [
      "台股",
      "颱風",
      "演唱會"
    ]
  }
}
```

**Result:** The tool returned today's ranked daily searches for Taiwan.

> **You:** Compare interest over time for Threads and X in Taiwan this month.

**AI call:** `google-trends-tw - tw_interest_over_time (MCP)(keywords: ["Threads", "X"], timeframe: "today 1-m")`

```json
{
  "status": "ok",
  "geo": "TW",
  "data": {
    "rows": [
      {"date": "2026-05-01", "Threads": 45, "X": 32},
      {"date": "2026-05-02", "Threads": 47, "X": 30}
    ]
  }
}
```

**Result:** You can directly compare normalized search interest between the two keywords over the requested timeframe.

> **You:** Show regional interest for the keyword '滑雪'.

**AI call:** `google-trends-tw - tw_interest_by_region (MCP)(keywords: ["滑雪"], timeframe: "today 12-m", resolution: "REGION")`

```json
{
  "status": "ok",
  "geo": "TW",
  "data": {
    "rows": [
      {"geoName": "台北市", "滑雪": 100},
      {"geoName": "新北市", "滑雪": 84}
    ]
  }
}
```

**Result:** Regional breakdown helps show where a topic is strongest within Taiwan.

> **You:** Suggest related topics for 'AI agent'.

**AI call:** `google-trends-tw - tw_keyword_suggestions (MCP)(keyword: "AI agent")`

```json
{
  "status": "ok",
  "geo": "TW",
  "data": {
    "suggestions": [
      {"title": "AI assistant", "type": "Topic"},
      {"title": "Autonomous agent", "type": "Topic"}
    ]
  }
}
```

**Result:** Suggestions are useful when you need a better topic token before running interest queries.

## Project Structure

```text
mcp-google-trends-tw/
├── app.py                         # FastMCP singleton
├── mcp_server.py                  # Entry point (stdio transport)
├── config/settings.py             # Taiwan defaults and optional env overrides
├── connectors/pytrends_client.py  # pytrends wrapper and dataframe helpers
├── tools/google_trends_tools.py   # Five Google Trends tools
├── scripts/auth/test_connection.py
└── tests/
    └── test_*.py                  # mocked unit tests and tool checks
```

## Development

```bash
# Setup
uv sync

# Live suggestions smoke test
uv run python scripts/auth/test_connection.py

# Unit tests (mocked)
uv run python tests/test_all_tools.py

# Run server locally
uv run mcp-google-trends-tw
```

See `scripts/auth/test_connection.py` for the no-secret connectivity smoke test.

## License

MIT License — see [LICENSE](LICENSE) for details.

## Google Trends Notes & Disclaimer

This project uses **pytrends**, an unofficial client for Google Trends. It does not use an official Google API.

> **Please note:** Google can rate-limit, reshape, or temporarily block Trends endpoints. The server wraps those failures into structured MCP errors, but you should still expect occasional upstream instability, especially during repeated polling or bulk queries.

Because the data is normalized by Google Trends, values are best interpreted comparatively rather than as raw search-volume counts.
