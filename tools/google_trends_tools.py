"""MCP tools for Taiwan Google Trends (pytrends)."""

from __future__ import annotations

from typing import Any, Callable, Optional

from pydantic import Field
from pydantic.fields import FieldInfo
from pytrends.exceptions import ResponseError, TooManyRequestsError

from app import mcp
from config import settings
from connectors.pytrends_client import (
    TaiwanTrendReq,
    dataframe_to_payload,
    get_taiwan_client,
    suggestions_to_payload,
)


def _val(v: Any, default: Any = None) -> Any:
    """Resolve MCP parameter values when tools are invoked directly (not via MCP)."""
    if v is None or isinstance(v, FieldInfo):
        return default
    return v


def _wrap_error(exc: BaseException) -> dict[str, Any]:
    if isinstance(exc, TooManyRequestsError):
        return {
            "status": "error",
            "error": {
                "type": "TooManyRequestsError",
                "message": str(exc),
                "hint": "Google Trends rate-limited this client; wait and retry (often ~60s between calls).",
            },
        }
    if isinstance(exc, ResponseError):
        return {
            "status": "error",
            "error": {
                "type": "ResponseError",
                "message": str(exc),
                "http_status": getattr(exc.response, "status_code", None),
                "hint": "Google may have changed or blocked this endpoint; pytrends is unofficial.",
            },
        }
    return {
        "status": "error",
        "error": {"type": type(exc).__name__, "message": str(exc)},
    }


def _run(callable_: Callable[[TaiwanTrendReq], Any]) -> dict[str, Any]:
    client = get_taiwan_client()
    try:
        result = callable_(client)
        return {"status": "ok", "geo": settings.GEO_TW, **result}
    except (ResponseError, TooManyRequestsError) as e:
        return _wrap_error(e)
    except Exception as e:  # noqa: BLE001 — surface Google/pandas failures to the client
        return _wrap_error(e)


@mcp.tool()
def tw_daily_trending_searches(
    geo: Optional[str] = Field(
        default=None,
        description="Region geo code (default TW). Use ISO 3166-1 alpha-2, e.g. TW.",
    ),
) -> dict[str, Any]:
    """Daily trending searches (Google Daily Trends) for the given region (default Taiwan)."""
    g = _val(geo, None) or settings.GEO_TW

    def op(client: TaiwanTrendReq) -> dict[str, Any]:
        series = client.today_searches(pn=g)
        payload = dataframe_to_payload(series)
        payload["ranked_queries"] = [str(x) for x in series.tolist()]
        return {"data": payload}

    return _run(op)


@mcp.tool()
def tw_realtime_trending_searches(
    geo: Optional[str] = Field(
        default=None,
        description="Region geo code (default TW), e.g. TW.",
    ),
    category: str = Field(
        default="all",
        description="Category filter (pytrends passthrough; default all).",
    ),
    count: int = Field(
        default=25,
        ge=1,
        le=300,
        description="Max number of trending stories (1–300).",
    ),
) -> dict[str, Any]:
    """Realtime search trends for the given region (default Taiwan)."""
    g = _val(geo, None) or settings.GEO_TW
    cat = _val(category, "all") or "all"
    n = _val(count, 25)

    def op(client: TaiwanTrendReq) -> dict[str, Any]:
        df = client.realtime_trending_searches(pn=g, cat=cat, count=int(n))
        return {"data": dataframe_to_payload(df)}

    return _run(op)


@mcp.tool()
def tw_interest_over_time(
    keywords: list[str] = Field(
        description="Search terms to compare (1–5 keywords).",
        min_length=1,
        max_length=5,
    ),
    timeframe: str = Field(
        default="now 7-d",
        description="Google Trends timeframe, e.g. 'now 7-d', 'today 3-m', 'today 5-y'.",
    ),
    gprop: str = Field(
        default="",
        description="Property: '' (web), images, news, youtube, froogle (Shopping).",
    ),
    geo: Optional[str] = Field(
        default=None,
        description="Geo for the series (default TW).",
    ),
) -> dict[str, Any]:
    """Interest over time for Taiwan (or overridden geo) for up to five keywords."""
    kw = _val(keywords, None) or []
    if not kw:
        return {"status": "error", "error": {"message": "keywords must not be empty"}}
    tf = _val(timeframe, "now 7-d") or "now 7-d"
    gp = _val(gprop, "") or ""
    g = _val(geo, None) or settings.GEO_TW

    def op(client: TaiwanTrendReq) -> dict[str, Any]:
        client.build_payload(list(kw), cat=0, timeframe=tf, geo=g, gprop=gp)
        df = client.interest_over_time()
        return {"data": dataframe_to_payload(df)}

    return _run(op)


@mcp.tool()
def tw_interest_by_region(
    keywords: list[str] = Field(
        description="Search terms (1–5 keywords).",
        min_length=1,
        max_length=5,
    ),
    timeframe: str = Field(
        default="now 7-d",
        description="Time window for regional breakdown.",
    ),
    resolution: str = Field(
        default="REGION",
        description="REGION, CITY, DMA, or COUNTRY (availability depends on geo).",
    ),
    include_low_volume: bool = Field(
        default=True,
        description="Include low-volume regions when True.",
    ),
    include_geo_code: bool = Field(
        default=False,
        description="Include ISO geo codes when True.",
    ),
    gprop: str = Field(default="", description="Same as interest over time."),
    geo: Optional[str] = Field(
        default=None,
        description="Geo for the payload (default TW).",
    ),
) -> dict[str, Any]:
    """Interest by sub-region within Taiwan (default) or another geo you set."""
    kw = _val(keywords, None) or []
    if not kw:
        return {"status": "error", "error": {"message": "keywords must not be empty"}}
    tf = _val(timeframe, "now 7-d") or "now 7-d"
    res = _val(resolution, "REGION") or "REGION"
    low = _val(include_low_volume, True)
    igc = _val(include_geo_code, False)
    gp = _val(gprop, "") or ""
    g = _val(geo, None) or settings.GEO_TW

    def op(client: TaiwanTrendReq) -> dict[str, Any]:
        client.build_payload(list(kw), cat=0, timeframe=tf, geo=g, gprop=gp)
        df = client.interest_by_region(
            resolution=res,
            inc_low_vol=bool(low),
            inc_geo_code=bool(igc),
        )
        return {"data": dataframe_to_payload(df)}

    return _run(op)


@mcp.tool()
def tw_keyword_suggestions(
    keyword: str = Field(description="Partial or full query to get Google Trends suggestions."),
) -> dict[str, Any]:
    """Keyword / topic suggestions (autocomplete) for refining a Trends query."""
    kw = _val(keyword, "")
    if not kw:
        return {"status": "error", "error": {"message": "keyword must not be empty"}}

    def op(client: TaiwanTrendReq) -> dict[str, Any]:
        raw = client.suggestions(kw)
        return {"data": {"suggestions": suggestions_to_payload(raw)}}

    return _run(op)
