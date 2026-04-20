# mcp-google-trends-tw

[MCP](https://modelcontextprotocol.io/) server that exposes **Taiwan-focused [Google Trends](https://trends.google.com/)** workflows through **[pytrends](https://github.com/GeneralMills/pytrends)**. No API keys: Google may still throttle or change responses at any time.

[繁體中文](README.zh-TW.md)

## Features

- **stdio JSON-RPC** — standard MCP transport (`mcp-google-trends-tw` entry point)
- **Taiwan defaults** — `geo=TW`, `hl=zh-TW`, timezone offset `480` (UTC+8) via `TrendReq`
- **Daily & realtime trending** — `tw_daily_trending_searches`, `tw_realtime_trending_searches` (Google endpoints may return 404 as their backend changes)
- **Interest over time** — up to five keywords, Taiwan or custom `geo`
- **Interest by region** — e.g. cities / regions within Taiwan (`resolution` passthrough)
- **Keyword suggestions** — Trends autocomplete topics
- **Tests without secrets** — unit tests mock `pytrends`; `scripts/auth/test_connection.py` does a live suggestions smoke test

## Prerequisites

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) recommended
- No credentials; optional `.env` only tunes timeouts / language (see `.env.example`)

## Installation

```bash
git clone https://github.com/asgard-ai-platform/mcp-google-trends-tw.git
cd mcp-google-trends-tw
uv sync
```

Run the installed console script:

```bash
uv run mcp-google-trends-tw
```

From source (stdio MCP server):

```bash
uv run python mcp_server.py
```

## Configuration

| Variable | Purpose | Default |
|----------|---------|---------|
| `GOOGLE_TRENDS_HL` | Host language (BCP 47) | `zh-TW` |
| `GOOGLE_TRENDS_TZ` | Minutes offset for pytrends | `480` |
| `PYTRENDS_TIMEOUT_CONNECT` | Connect timeout (seconds) | `10` |
| `PYTRENDS_TIMEOUT_READ` | Read timeout (seconds) | `30` |

Copy `.env.example` to `.env` if you want to set these; nothing is secret.

## MCP clients

**Cursor / Claude Code:** see `.mcp.json` in this repo (runs `uv run mcp-google-trends-tw`).

**Claude Desktop** (example):

```json
{
  "mcpServers": {
    "google-trends-tw": {
      "command": "uv",
      "args": ["run", "mcp-google-trends-tw"],
      "cwd": "/absolute/path/to/mcp-google-trends-tw"
    }
  }
}
```

## Tools

| Tool | Description |
|------|-------------|
| `tw_daily_trending_searches` | Daily trending searches (`today_searches`), default geo `TW` |
| `tw_realtime_trending_searches` | Realtime trending stories, default `TW` |
| `tw_interest_over_time` | Interest over time for 1–5 keywords (default geo `TW`) |
| `tw_interest_by_region` | Breakdown by region / city / etc. |
| `tw_keyword_suggestions` | Autocomplete / topic suggestions |

Successful results return `status: ok` and a `data` object (tables as `{ "rows", "columns" }`). Errors return `status: error` with `error.type`, `error.message`, and often a `hint`.

## Usage examples

### “What are today’s daily trending searches in Taiwan?”

**AI calls:** `tw_daily_trending_searches()` (optional `geo` override).

### “Compare interest for 奶茶 vs 手搖飲 over the last week in Taiwan”

**AI calls:** `tw_interest_over_time(keywords=["奶茶", "手搖飲"], timeframe="now 7-d")`

### “Where in Taiwan is 珍珠奶茶 searched most?”

**AI calls:** `tw_interest_by_region(keywords=["珍珠奶茶"], resolution="REGION", timeframe="now 7-d")`

### “Suggest refined topics for 台積電”

**AI calls:** `tw_keyword_suggestions(keyword="台積電")`

## Development

```bash
# Live suggestions smoke test (network)
uv run python scripts/auth/test_connection.py

# Unit tests (mocked; no secrets)
uv run python tests/test_all_tools.py
```

## Architecture

```
stdio → mcp_server.py → app.py (FastMCP) → tools/google_trends_tools.py → connectors/pytrends_client.py (TaiwanTrendReq)
```

## Caveats

- **Unofficial API:** pytrends scrapes Google Trends; Google can change or block endpoints (404/429).
- **Rate limits:** Not documented; space out calls. pytrends docs mention ~60s waits after heavy throttling.
- **urllib3:** This server keeps pytrends `retries=0` because pytrends’ `Retry(method_whitelist=…)` is incompatible with **urllib3 2.x**. To use retries, pin `urllib3<2` or patch upstream pytrends.
- **Daily / realtime / legacy hot-trends URLs** may intermittently return **404** depending on region and Google’s backend.

## License

MIT
