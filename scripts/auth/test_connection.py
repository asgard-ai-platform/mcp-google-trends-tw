#!/usr/bin/env python3
"""Smoke test: reach Google Trends via pytrends (no API keys or secrets).

Usage:
    uv run python scripts/auth/test_connection.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from connectors.pytrends_client import get_taiwan_client


def main() -> None:
    print("=" * 50)
    print("Google Trends (Taiwan) — connectivity smoke test")
    print("=" * 50)
    print("Optional env: GOOGLE_TRENDS_HL, GOOGLE_TRENDS_TZ, PYTRENDS_TIMEOUT_*")
    print()

    client = get_taiwan_client()
    try:
        topics = client.suggestions("台灣")
    except Exception as e:  # noqa: BLE001
        print(f"FAIL: suggestions request: {e}")
        sys.exit(1)

    if not topics:
        print("WARN: empty suggestions list (unexpected).")
    else:
        print(f"OK: received {len(topics)} suggestion(s). Example: {topics[0].get('title', topics[0])}")
    print("\nReady to run the MCP server (no credentials required).")


if __name__ == "__main__":
    main()
