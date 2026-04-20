"""Defaults for Taiwan Google Trends via pytrends (no API keys)."""

import os

# ISO 3166-1 alpha-2 country code for Taiwan
GEO_TW: str = "TW"

# UI / suggestion language (BCP 47)
DEFAULT_HL: str = os.environ.get("GOOGLE_TRENDS_HL", "zh-TW")

# Timezone offset in minutes (pytrends convention; UTC+8 → 480)
DEFAULT_TZ: int = int(os.environ.get("GOOGLE_TRENDS_TZ", "480"))

# Request timeouts (connect, read) in seconds
DEFAULT_TIMEOUT: tuple[int, int] = (
    int(os.environ.get("PYTRENDS_TIMEOUT_CONNECT", "10")),
    int(os.environ.get("PYTRENDS_TIMEOUT_READ", "30")),
)

# Note: pytrends + urllib3 2.x breaks when retries > 0 (Retry.method_whitelist).
# Keep retries at 0 unless you pin urllib3<2 or patch pytrends.
