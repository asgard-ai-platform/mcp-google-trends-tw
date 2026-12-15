# MCP 台灣 Google Trends

[![PyPI version](https://img.shields.io/pypi/v/mcp-google-trends-tw)](https://pypi.org/project/mcp-google-trends-tw/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-google-trends-tw)](https://pypi.org/project/mcp-google-trends-tw/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-google-trends-tw)](https://github.com/asgard-ai-platform/mcp-google-trends-tw/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-google-trends-tw)](https://github.com/asgard-ai-platform/mcp-google-trends-tw/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-google-trends-tw)](https://github.com/asgard-ai-platform/mcp-google-trends-tw/commits/main)

面向台灣場景的 **Google Trends** MCP 伺服器，透過 [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) 將 pytrends 工具暴露為 AI 可呼叫能力。

[English](README.md)

## 功能特色

- **五個 MCP 工具** — 每日熱搜、即時熱搜、時間趨勢、區域熱度、關鍵字建議
- **stdio JSON-RPC 2.0** — 標準 MCP 傳輸協定
- **`@mcp.tool()` 裝飾器** — 型別化工具註冊，統一回傳 `{status, data|error}`
- **台灣優先預設值** — 預設 `geo=TW` 與台灣導向的 pytrends client 設定
- **不需 API key** — 使用 pytrends 對接 Google Trends 公開介面
- **內建錯誤整形** — 將 rate limit 與 upstream failure 包成結構化 MCP 回應

## 快速開始

### 安裝

本套件尚未發布到 PyPI，以下指令皆直接由 GitHub 安裝。

**環境需求**

- Python `3.10+`
- `uv`（建議）或 `pip` 擇一
- 可連線至 Google Trends 的網路環境

#### 方式 1 — `uvx`（不安裝，按需執行）

```bash
uvx --from git+https://github.com/asgard-ai-platform/mcp-google-trends-tw.git mcp-google-trends-tw
```

#### 方式 2 — `pip` / `uv pip`

```bash
pip install git+https://github.com/asgard-ai-platform/mcp-google-trends-tw.git
# or
uv pip install git+https://github.com/asgard-ai-platform/mcp-google-trends-tw.git
```

安裝後即可使用 `mcp-google-trends-tw` 指令。

#### 方式 3 — 由原始碼安裝

```bash
git clone https://github.com/asgard-ai-platform/mcp-google-trends-tw.git
cd mcp-google-trends-tw
uv sync
uv run mcp-google-trends-tw
```

伺服器透過 stdio 走 MCP 協定，請依你使用的 client 加入設定：

### 搭配 Claude Code 使用

加入專案的 `.mcp.json`：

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

### 搭配 Claude Desktop 使用

`~/Library/Application Support/Claude/claude_desktop_config.json`（macOS）
或 `%APPDATA%\Claude\claude_desktop_config.json`（Windows）：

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

### 搭配 Cursor 使用

`~/.cursor/mcp.json`：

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

### 環境變數

| 變數 | 效果 |
|---|---|
| `GOOGLE_TRENDS_HL` | 傳給 pytrends 的介面 / 回應語言（預設為台灣語系）。 |
| `GOOGLE_TRENDS_TZ` | 傳給 pytrends 的時區偏移。 |
| `PYTRENDS_TIMEOUT_CONNECT` | 覆寫連線逾時設定。 |
| `PYTRENDS_TIMEOUT_READ` | 覆寫讀取逾時設定。 |

MCP 伺服器是由 MCP client 啟動，而不是由你的 shell 啟動；在 `~/.zshrc` 或 `~/.bashrc` 中 export 的變數**不會**傳給伺服器。請把變數放進 client 設定的 `env` 區塊，修改後重新啟動 client。

## 工具（5）

| 工具 | 說明 |
|---|---|
| `tw_daily_trending_searches` | 取得 Google 台灣（或其他 `geo`）的每日熱門搜尋，回傳當日排序後的查詢。 |
| `tw_realtime_trending_searches` | 取得台灣（或其他 `geo`）的即時熱門話題，可選填 `category` 與 `count`。 |
| `tw_interest_over_time` | 在指定時間範圍（例如 `now 7-d`、`today 3-m` 或 `today 5-y`）內比較最多五個關鍵字的搜尋熱度。 |
| `tw_interest_by_region` | 依台灣（或其他 `geo`）的次級地區拆解關鍵字熱度，可選填解析度與低搜尋量處理方式。 |
| `tw_keyword_suggestions` | 取得 Google Trends 的主題 / 關鍵字建議，用來調整查詢。 |

## 工具使用範例

> **You：** 今天台灣熱門搜尋是什麼？

**AI call：** `google-trends-tw - tw_daily_trending_searches (MCP)()`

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

**Result：** Tool 已回傳台灣今日每日熱搜排行。

> **You：** 比較 Threads 跟 X 在台灣這個月的熱度變化。

**AI call：** `google-trends-tw - tw_interest_over_time (MCP)(keywords: ["Threads", "X"], timeframe: "today 1-m")`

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

**Result：** 你可以直接比較這兩個關鍵字在指定時窗內的 normalized search interest。

> **You：** 幫我看「滑雪」在台灣各地哪裡最熱。

**AI call：** `google-trends-tw - tw_interest_by_region (MCP)(keywords: ["滑雪"], timeframe: "today 12-m", resolution: "REGION")`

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

**Result：** 區域拆解有助於判斷某個主題在台灣哪裡最有聲量。

> **You：** 幫我找「AI agent」的相關 topic 建議。

**AI call：** `google-trends-tw - tw_keyword_suggestions (MCP)(keyword: "AI agent")`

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

**Result：** 當你還不確定最佳查詢詞時，suggestions 很適合先拿來 refine topic token。

## 專案結構

```text
mcp-google-trends-tw/
├── app.py                         # FastMCP 單例
├── mcp_server.py                  # 入口（stdio 傳輸）
├── config/settings.py             # 台灣預設值與可選 env override
├── connectors/pytrends_client.py  # pytrends wrapper 與 dataframe helper
├── tools/google_trends_tools.py   # 五個 Google Trends 工具
├── scripts/auth/test_connection.py
└── tests/
    └── test_*.py                  # mocked unit tests 與 tool checks
```

## 開發

```bash
# Setup
uv sync

# Live suggestions smoke test
uv run python scripts/auth/test_connection.py

# Unit tests（mocked）
uv run python tests/test_all_tools.py

# Run server locally
uv run mcp-google-trends-tw
```

`scripts/auth/test_connection.py` 會做不需密鑰的 connectivity smoke test。

## 授權

MIT License — 詳見 [LICENSE](LICENSE)。

## Google Trends 注意事項與聲明

本專案使用的是 **pytrends**，屬於 Google Trends 的 unofficial client，並非 Google 官方 API。

> **請注意：** Google 可能會對 Trends endpoint 做 rate limit、回傳格式調整，或暫時封鎖。server 會把這些 failure 包成結構化 MCP error，但實務上仍應預期 upstream 偶發不穩，尤其在短時間重複輪詢或大量查詢時。

另外，Google Trends 的數值是 normalized 後的相對熱度，應以相對比較來理解，而不是把它當成原始搜尋量。
