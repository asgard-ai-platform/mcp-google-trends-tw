# Contributing

Thank you for contributing to this MCP Server!

## Setup

```bash
git clone https://github.com/asgard-ai-platform/mcp-google-trends-tw.git
cd mcp-google-trends-tw
uv sync
# Optional: cp .env.example .env
```

## Adding a New Tool

1. **Choose module**: Pick an existing file in `tools/` or create a new `tools/{domain}_tools.py`
2. **Import helpers**: `from connectors.pytrends_client import get_taiwan_client, dataframe_to_payload`
3. **Write the tool**:
   ```python
   from app import mcp
   from pydantic import Field

   @mcp.tool()
   def my_new_tool(
       param: str = Field(description="What this param does"),
   ) -> dict:
       """What this tool does — shown in MCP tools/list."""
       client = get_taiwan_client()
       # call client.build_payload / interest_over_time / …
       return {"status": "ok", "data": {}}
   ```
4. **Register**: If you created a new module, add `import tools.{module}  # noqa: F401` in `mcp_server.py`
5. **Test**: Add a test case in `tests/test_all_tools.py`
6. **Verify**: Run `python tests/test_all_tools.py`

## Code Conventions

- English for code, docstrings, and tool descriptions
- Use `connectors/pytrends_client.py` — keep HTTP usage inside pytrends / connector helpers
- All tools return `dict`
- Use Pydantic `Field()` for parameter descriptions
- Only add dependencies that your connector type requires

## Testing

Tests: mocked unit tests + optional live smoke test:
```bash
uv run python scripts/auth/test_connection.py   # Live suggestions (no secrets)
uv run python tests/test_all_tools.py           # Unit tests
```

## Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/add-new-tool`
3. Make your changes
4. Run tests
5. Submit a PR with a clear description
