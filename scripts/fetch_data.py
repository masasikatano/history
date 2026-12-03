#!/usr/bin/env python3
"""Fetch longest public series into docs/data/*.json. No interpolation or splicing."""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from output import default_events, drop_weekends, range_of, write_json, write_meta, write_series
from series_config import SERIES
from sources.fred import fred_observations
from sources.yahoo import fetch_yahoo_daily

ROOT = Path(__file__).resolve().parents[1]
DOCS_DATA = ROOT / "docs" / "data"

DATA_START = "2015-01-01"  # keep data from 2015 onwards only
def load_env() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        os.environ.setdefault(key.strip(), val.strip())


def main() -> int:
    load_env()
    fred_key = os.environ.get("FRED_API_KEY")
    if not fred_key:
        print("FRED_API_KEY is required in .env", file=sys.stderr)
        return 1

    snapshot = datetime.now(timezone.utc).date().isoformat()

    series_list = []
    for entry in SERIES:
        print(f"Fetching {entry['id']} ({entry['name']})…")
        if entry["kind"] == "yahoo":
            points = fetch_yahoo_daily(entry["yahoo_symbol"], entry["name"])
        else:
            points = fred_observations(entry["fred_id"], fred_key)
        points = [p for p in points if p["date"] >= DATA_START]
        if entry.get("weekdays_only"):
            points = drop_weekends(points)
        if not points:
            print(f"  {entry['id']}: no points since {DATA_START}, skipping", file=sys.stderr)
            return 1
        series_list.append(write_series(DOCS_DATA, entry, points))
        start, end = range_of(points)
        print(f"  {entry['id']}: {len(points)} points {start} → {end} ({entry['frequency']})")

    write_meta(DOCS_DATA, snapshot, series_list)

    events_path = DOCS_DATA / "events.json"
    if not events_path.exists():
        write_json(events_path, default_events())
        print("Wrote default events.json")
    else:
        print("Kept existing events.json")

    print(f"Snapshot {snapshot} written to {DOCS_DATA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
