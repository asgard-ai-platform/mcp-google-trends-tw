"""PyTrends wrapper with Taiwan-oriented defaults and JSON-serializable helpers."""

from __future__ import annotations

import json
from typing import Any

import pandas as pd
from pytrends.request import TrendReq

from config import settings


class TaiwanTrendReq(TrendReq):
    """TrendReq with instance ``tz`` applied to daily/realtime endpoints.

    Upstream pytrends hard-codes U.S.-oriented ``tz`` values in ``today_searches`` and
    ``realtime_trending_searches``, which breaks non-U.S. regions.
    """

    def today_searches(self, pn: str | None = None) -> pd.Series:
        geo = pn if pn is not None else settings.GEO_TW
        forms = {"ns": 15, "geo": geo, "tz": str(self.tz), "hl": self.hl}
        req_json = self._get_data(
            url=TrendReq.TODAY_SEARCHES_URL,
            method=TrendReq.GET_METHOD,
            trim_chars=5,
            params=forms,
            **self.requests_args,
        )["default"]["trendingSearchesDays"][0]["trendingSearches"]
        result_df = pd.DataFrame(trend["title"] for trend in req_json)
        return result_df.iloc[:, -1]

    def realtime_trending_searches(
        self,
        pn: str | None = None,
        cat: str = "all",
        count: int = 300,
    ) -> pd.DataFrame:
        geo = pn if pn is not None else settings.GEO_TW
        ri_value = 300
        if count < ri_value:
            ri_value = count
        rs_value = 200
        if count < rs_value:
            rs_value = count - 1
        forms = {
            "ns": 15,
            "geo": geo,
            "tz": str(self.tz),
            "hl": self.hl,
            "cat": cat,
            "fi": "0",
            "fs": "0",
            "ri": ri_value,
            "rs": rs_value,
            "sort": 0,
        }
        req_json = self._get_data(
            url=TrendReq.REALTIME_TRENDING_SEARCHES_URL,
            method=TrendReq.GET_METHOD,
            trim_chars=5,
            params=forms,
        )["storySummaries"]["trendingStories"]
        wanted_keys = ["entityNames", "title"]
        final_json = [
            {key: ts[key] for key in ts.keys() if key in wanted_keys} for ts in req_json
        ]
        return pd.DataFrame(final_json)


def get_taiwan_client() -> TaiwanTrendReq:
    """Build a ``TaiwanTrendReq`` with project defaults.

    ``retries`` and ``backoff_factor`` stay at 0: pytrends uses urllib3's ``Retry`` with
    ``method_whitelist``, which breaks on urllib3 2.x. Callers can add proxies / spacing
    in their environment if Google rate-limits them.
    """
    return TaiwanTrendReq(
        hl=settings.DEFAULT_HL,
        tz=settings.DEFAULT_TZ,
        geo=settings.GEO_TW,
        timeout=settings.DEFAULT_TIMEOUT,
        retries=0,
        backoff_factor=0,
    )


def dataframe_to_payload(df: pd.DataFrame | pd.Series | None) -> dict[str, Any]:
    """Convert a pandas DataFrame or Series to JSON-friendly structures."""
    if df is None:
        return {"rows": [], "columns": []}
    if isinstance(df, pd.Series):
        df = df.to_frame(name="value")
    if df.empty:
        return {"rows": [], "columns": list(df.columns)}
    out = df.reset_index()
    if isinstance(out.columns, pd.MultiIndex):
        flat: list[str] = []
        for col in out.columns:
            if isinstance(col, tuple):
                flat.append(" / ".join(str(p) for p in col if str(p) != ""))
            else:
                flat.append(str(col))
        out.columns = flat
    records = json.loads(out.to_json(orient="records", date_format="iso"))
    return {"rows": records, "columns": list(out.columns)}


def suggestions_to_payload(topics: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """Normalize suggestions API list."""
    if not topics:
        return []
    return list(topics)
