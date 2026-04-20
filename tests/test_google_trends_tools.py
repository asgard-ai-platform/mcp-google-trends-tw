"""MCP tool tests with mocked pytrends client (no secrets, no live Google by default)."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

import pandas as pd

from tools import google_trends_tools as gt


class TestGoogleTrendsToolsMocked(unittest.TestCase):
    @patch.object(gt, "get_taiwan_client")
    def test_tw_daily_trending_searches_ok(self, mock_get: MagicMock) -> None:
        client = MagicMock()
        mock_get.return_value = client
        client.today_searches.return_value = pd.Series(["熱門A", "熱門B"], name="title")

        out = gt.tw_daily_trending_searches()
        self.assertEqual(out["status"], "ok")
        self.assertIn("ranked_queries", out["data"])
        self.assertEqual(out["data"]["ranked_queries"], ["熱門A", "熱門B"])

    @patch.object(gt, "get_taiwan_client")
    def test_tw_interest_over_time_ok(self, mock_get: MagicMock) -> None:
        client = MagicMock()
        mock_get.return_value = client
        idx = pd.date_range("2026-04-01", periods=2, freq="D")
        client.interest_over_time.return_value = pd.DataFrame(
            {"咖啡": [10, 20]}, index=idx
        )

        out = gt.tw_interest_over_time(keywords=["咖啡"], timeframe="now 7-d")
        self.assertEqual(out["status"], "ok")
        self.assertGreaterEqual(len(out["data"]["rows"]), 1)

    @patch.object(gt, "get_taiwan_client")
    def test_tw_keyword_suggestions_ok(self, mock_get: MagicMock) -> None:
        client = MagicMock()
        mock_get.return_value = client
        client.suggestions.return_value = [{"title": "台灣", "mid": "/m/06f32", "type": "Country"}]

        out = gt.tw_keyword_suggestions(keyword="台")
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["data"]["suggestions"][0]["title"], "台灣")

    @patch.object(gt, "get_taiwan_client")
    def test_tw_interest_by_region_ok(self, mock_get: MagicMock) -> None:
        client = MagicMock()
        mock_get.return_value = client
        client.interest_by_region.return_value = pd.DataFrame(
            {"咖啡": [100, 80]},
            index=["台北市", "高雄市"],
        )

        out = gt.tw_interest_by_region(keywords=["咖啡"])
        self.assertEqual(out["status"], "ok")
        self.assertEqual(len(out["data"]["rows"]), 2)

    @patch.object(gt, "get_taiwan_client")
    def test_tw_realtime_trending_searches_ok(self, mock_get: MagicMock) -> None:
        client = MagicMock()
        mock_get.return_value = client
        client.realtime_trending_searches.return_value = pd.DataFrame(
            [{"title": "Story 1", "entityNames": ["x"]}]
        )

        out = gt.tw_realtime_trending_searches(count=5)
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["data"]["rows"][0]["title"], "Story 1")


if __name__ == "__main__":
    unittest.main()
