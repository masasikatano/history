"""JSON output: series files, meta.json, default events.json."""

from __future__ import annotations

import json
from pathlib import Path


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def range_of(points: list[dict]) -> tuple[str | None, str | None]:
    if not points:
        return None, None
    return points[0]["date"], points[-1]["date"]


def drop_weekends(points: list[dict]) -> list[dict]:
    """Drop Saturday/Sunday points (e.g. Yahoo FX daily includes weekends)."""
    from datetime import date

    return [p for p in points if date.fromisoformat(p["date"]).weekday() < 5]


def write_series(data_dir: Path, entry: dict, points: list[dict]) -> dict:
    series = {k: v for k, v in entry.items() if k not in ("kind", "fred_id", "yahoo_symbol", "weekdays_only")}
    series["points"] = points
    write_json(data_dir / f"{entry['id']}.json", series)
    return series


def write_meta(data_dir: Path, snapshot: str, series_list: list[dict]) -> dict:
    meta = {
        "snapshotDate": snapshot,
        "note": "2015年以降。補間・つなぎはしない。",
        "sources": [
            {
                "id": s["id"],
                "name": s["name"],
                "source": s["source"],
                "sourceUrl": s["sourceUrl"],
                "license": s["license"],
                "frequency": s["frequency"],
                "start": range_of(s["points"])[0],
                "end": range_of(s["points"])[1],
                "count": len(s["points"]),
            }
            for s in series_list
        ],
        "disclaimer": (
            "本サイトは学習用の歴史的チャートです。投資助言、売買推奨、"
            "ポートフォリオ提案ではありません。ライブ価格は表示しません。"
        ),
    }
    write_json(data_dir / "meta.json", meta)
    return meta


def default_events() -> list[dict]:
    return [
        {
            "start": "1929-10-24",
            "end": "1933-03-04",
            "title": "世界恐慌",
            "series": ["sp500"],
            "source": "Federal Reserve History; NYSE crash week of 24 Oct 1929; US banking holiday March 1933",
            "sourceUrl": "https://www.federalreservehistory.org/essays/great-depression",
        },
        {
            "start": "1979-10-06",
            "end": "1982-08-17",
            "title": "ボルカー・ショック",
            "series": ["us10y", "sp500"],
            "source": "Fed Saturday Night Special 6 Oct 1979; 1980–82 recessions; Aug 1982 bull-market turn",
            "sourceUrl": "https://www.federalreservehistory.org/essays/anti-inflation-measures",
        },
        {
            "start": "1985-09-22",
            "end": "1988-12-31",
            "title": "プラザ合意後の円高",
            "series": ["usdjpy"],
            "source": "Plaza Accord 22 Sep 1985; subsequent USD/JPY decline through late 1980s",
            "sourceUrl": "https://www.federalreservehistory.org/essays/plaza-accord",
        },
        {
            "start": "1987-10-19",
            "end": "1987-12-31",
            "title": "ブラックマンデー",
            "series": ["sp500", "nikkei"],
            "source": "19 Oct 1987 crash; recovery into year-end 1987",
            "sourceUrl": "https://www.federalreservehistory.org/essays/stock-market-crash-of-1987",
        },
        {
            "start": "1997-07-02",
            "end": "1998-12-31",
            "title": "アジア通貨危機",
            "series": ["nikkei", "usdjpy"],
            "source": "Thai baht float 2 Jul 1997; regional crisis through 1998",
            "sourceUrl": "https://www.federalreservehistory.org/essays/asian-financial-crisis",
        },
        {
            "start": "2000-03-10",
            "end": "2002-10-09",
            "title": "ITバブル崩壊",
            "series": ["sp500", "nikkei"],
            "source": "NASDAQ peak 10 Mar 2000; S&P 500 trough 9 Oct 2002",
            "sourceUrl": "https://www.federalreservehistory.org/essays/stock-market-crash-of-2000-02",
        },
        {
            "start": "2008-09-15",
            "end": "2009-03-09",
            "title": "リーマン・ショック",
            "series": ["sp500", "nikkei", "usdjpy", "us10y"],
            "source": "Lehman Brothers bankruptcy 15 Sep 2008; S&P 500 trough 9 Mar 2009",
            "sourceUrl": "https://www.federalreservehistory.org/essays/great-recession-and-its-aftermath",
        },
        {
            "start": "2010-04-23",
            "end": "2012-07-26",
            "title": "欧州債務危機",
            "series": ["sp500", "us10y"],
            "source": "First Greek EU/IMF programme request Apr 2010; ECB OMT speech 26 Jul 2012",
            "sourceUrl": "https://www.ecb.europa.eu/press/key/date/2012/html/sp120726.en.html",
        },
        {
            "start": "2020-02-19",
            "end": "2020-03-23",
            "title": "コロナショック",
            "series": ["sp500", "nikkei", "usdjpy", "us10y"],
            "source": "S&P 500 peak 19 Feb 2020; trough 23 Mar 2020",
            "sourceUrl": "https://www.federalreservehistory.org/essays/coronavirus-covid-19-pandemic",
        },
        {
            "start": "2022-01-13",
            "end": "2022-11-09",
            "title": "The Great Tightening",
            "series": ["usdjpy", "us10y"],
            "source": "Inflation surge and Fed hiking cycle from 2022; BOJ YCC kept Japanese yields pinned, widening the US–Japan rate gap. USD/JPY and UST 10Y both advanced in two legs around a mid-year pause. Yen-buying intervention in Sep–Oct 2022 is a separate USD/JPY event, not a driver of the UST move",
            "sourceUrl": "https://www.federalreserve.gov/publications/2022-ar-monetary-policy.htm",
        },
        {
            "start": "2022-09-22",
            "end": "2022-10-24",
            "title": "24年ぶり円買い介入（2022年）",
            "series": ["usdjpy"],
            "source": "First yen-buying intervention in 24 years on 22 Sep 2022; follow-up around 21–24 Oct 2022",
            "sourceUrl": "https://www.mof.go.jp/english/policy/international_policy/economic_report/",
        },
    ]
