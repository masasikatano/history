"""Yahoo Finance daily fetch and parse (S&P 500, USD/JPY)."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone

from .fred import http_get

# Yahoo rejects non-browser User-Agents with 429, so use a browser-like one.
YAHOO_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"

PERIOD_START = 1420070400  # 2015-01-01T00:00:00Z


def yahoo_url(symbol: str) -> str:
    return (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
        f"?period1={PERIOD_START}&period2=9999999999&interval=1d&events=history"
    )


def parse_yahoo_chart(payload: dict) -> list[dict]:
    """Parse a Yahoo v8 chart payload into [{date, value}].

    Prefers adjusted close, falls back to close.
    UTC calendar date matches the trading date.
    """
    result = payload.get("chart", {}).get("result", [None])[0]
    error = payload.get("chart", {}).get("error")
    if result is None:
        raise RuntimeError(f"Yahoo Finance error: {error or payload}")
    timestamps = result.get("timestamp", [])
    indicators = result.get("indicators", {})
    quotes = indicators.get("quote", [{}])[0]
    adjclose_info = indicators.get("adjclose", [{}])[0]
    adjclose = adjclose_info.get("adjclose", [])
    close = quotes.get("close", [])
    points = []
    for i, ts in enumerate(timestamps):
        if adjclose and i < len(adjclose) and adjclose[i] is not None:
            val = adjclose[i]
        elif i < len(close) and close[i] is not None:
            val = close[i]
        else:
            continue
        dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        points.append({"date": dt.date().isoformat(), "value": float(val)})
    if not points:
        raise RuntimeError("No points parsed from Yahoo Finance")
    return points


def fetch_yahoo_daily(symbol: str, label: str, retries: int = 3) -> list[dict]:
    """Fetch daily bars for a Yahoo symbol from 2015-01-01 onwards."""
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            payload = json.loads(http_get(yahoo_url(symbol), user_agent=YAHOO_UA).decode("utf-8"))
            return parse_yahoo_chart(payload)
        except Exception as exc:
            last_err = exc
            time.sleep(2**attempt)
    raise RuntimeError(f"Yahoo Finance request failed for {label}: {last_err}")


def fetch_yahoo_sp500() -> list[dict]:
    """Fetch daily S&P 500 from Yahoo Finance (2015-01-01 onwards)."""
    return fetch_yahoo_daily("%5EGSPC", "S&P500")
