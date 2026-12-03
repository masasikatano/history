"""FRED API access with retry."""

from __future__ import annotations

import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

FRED_OBS = "https://api.stlouisfed.org/fred/series/observations"


def http_get(url: str, timeout: int = 60, user_agent: str = "history-macro-site/1.0") -> bytes:
    req = Request(url, headers={"User-Agent": user_agent})
    with urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fred_observations(series_id: str, api_key: str, retries: int = 3) -> list[dict]:
    """Fetch ascending observations, skipping missing values."""
    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "sort_order": "asc",
        "observation_start": "1800-01-01",
    }
    url = f"{FRED_OBS}?{urlencode(params)}"
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            payload = json.loads(http_get(url).decode("utf-8"))
            break
        except Exception as exc:  # network or decode error: retry with backoff
            last_err = exc
            time.sleep(2**attempt)
    else:
        raise RuntimeError(f"FRED request failed for {series_id}: {last_err}")
    if "observations" not in payload:
        raise RuntimeError(f"FRED error for {series_id}: {payload}")
    points = []
    for obs in payload["observations"]:
        val = obs.get("value")
        if val in (None, ".", ""):
            continue
        points.append({"date": obs["date"], "value": float(val)})
    return points
