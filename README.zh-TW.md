# mcp-google-trends-tw

以 **[pytrends](https://github.com/GeneralMills/pytrends)** 包裝 **台灣為主的 [Google 搜尋趨勢](https://trends.google.com/)** 工作流程的 [MCP](https://modelcontextprotocol.io/) 伺服器。不需 API 金鑰；Google 仍可能隨時限流或變更回應格式。

[English](README.md)

## 功能

- **stdio JSON-RPC** — 標準 MCP 傳輸（`mcp-google-trends-tw` 進入點）
- **台灣預設** — `geo=TW`、`hl=zh-TW`、時區偏移 `480`（UTC+8）
- **每日與即時熱搜** — `tw_daily_trending_searches`、`tw_realtime_trending_searches`（Google 端點可能因後端改版回傳 404）
- **搜尋熱度變化** — 最多五組關鍵字，預設台灣或可自訂 `geo`
- **依地區熱度** — 例如台灣縣市／區域（`resolution` 原樣傳給 pytrends）
- **關鍵字建議** — Trends 自動完成主題
- **不需密鑰的測試** — 單元測試 mock `pytrends`；`scripts/auth/test_connection.py` 做即時建議連線煙霧測試

## 需求

- Python 3.10+
- 建議使用 [uv](https://github.com/astral-sh/uv)
- 無需憑證；可選 `.env` 僅調整逾時／語系（見 `.env.example`）

## 安裝

```bash
git clone https://github.com/asgard-ai-platform/mcp-google-trends-tw.git
cd mcp-google-trends-tw
uv sync
```

執行已安裝的指令：

```bash
uv run mcp-google-trends-tw
```

從原始碼（stdio MCP）：

```bash
uv run python mcp_server.py
```

## 設定

| 變數 | 用途 | 預設 |
|------|------|------|
| `GOOGLE_TRENDS_HL` | 介面語系（BCP 47） | `zh-TW` |
| `GOOGLE_TRENDS_TZ` | pytrends 分鐘偏移 | `480` |
| `PYTRENDS_TIMEOUT_CONNECT` | 連線逾時（秒） | `10` |
| `PYTRENDS_TIMEOUT_READ` | 讀取逾時（秒） | `30` |

需要時將 `.env.example` 複製為 `.env`；無需機密。

## MCP 客戶端

**Cursor / Claude Code：** 參考本 repo 的 `.mcp.json`（執行 `uv run mcp-google-trends-tw`）。

**Claude Desktop**（範例）：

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

## 工具一覽

| 工具 | 說明 |
|------|------|
| `tw_daily_trending_searches` | 每日熱門搜尋（`today_searches`），預設 `TW` |
| `tw_realtime_trending_searches` | 即時搜尋趨勢故事，預設 `TW` |
| `tw_interest_over_time` | 1–5 組關鍵字熱度（預設 geo `TW`） |
| `tw_interest_by_region` | 依地區／城市等維度拆解 |
| `tw_keyword_suggestions` | 關鍵字／主題建議 |

成功時回傳 `status: ok` 與 `data`（表格為 `{ "rows", "columns" }`）。失敗時為 `status: error` 與 `error.type`、`error.message`，通常含 `hint`。

## 使用範例

### 「台灣今天每日熱搜是什麼？」

**AI 呼叫：** `tw_daily_trending_searches()`（可選 `geo` 覆寫）。

### 「比較過去一週在台灣 奶茶 與 手搖飲 的熱度」

**AI 呼叫：** `tw_interest_over_time(keywords=["奶茶", "手搖飲"], timeframe="now 7-d")`

### 「珍珠奶茶 在台灣哪裡搜尋最多？」

**AI 呼叫：** `tw_interest_by_region(keywords=["珍珠奶茶"], resolution="REGION", timeframe="now 7-d")`

### 「幫 台積電 找更精準的趨勢主題建議」

**AI 呼叫：** `tw_keyword_suggestions(keyword="台積電")`

## 開發

```bash
# 即時建議連線煙霧測試（需網路）
uv run python scripts/auth/test_connection.py

# 單元測試（mock；不需密鑰）
uv run python tests/test_all_tools.py
```

## 架構

```
stdio → mcp_server.py → app.py（FastMCP）→ tools/google_trends_tools.py → connectors/pytrends_client.py（TaiwanTrendReq）
```

## 注意事項

- **非官方介面：** pytrends 依賴 Google Trends 非公開行為；Google 可能變更或封鎖端點（404／429）。
- **頻率限制：** 無公開文件；請拉開呼叫間隔。pytrends 文件提到大量限流後可嘗試約 60 秒間隔。
- **urllib3：** 本專案將 pytrends 的 `retries` 固定為 `0`，因 pytrends 使用 `Retry(method_whitelist=…)` 與 **urllib3 2.x** 不相容。若需重試，可改 pin `urllib3<2` 或上游修補 pytrends。
- **每日／即時／舊版熱搜 URL** 可能因區域與 Google 後端而間歇性 **404**。

## 授權

MIT
