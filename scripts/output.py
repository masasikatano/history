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
            'start': "2015-05-21",
            'end': "2017-04-21",
            'title': "チャイナ・ショック（2015）、上海サーキットブレーカー混乱（2016）",
            'series': ["sp500", "vix", "nikkei"],
            'summary': "中国株の信用取引規制強化、景気減速懸念、人民元切り下げ、新導入のサーキットブレーカーがパニック売りを誘発",
            'source': "S&P 500 drawdown from peak 21 May 2015 to 11 Feb 2016 trough amid Shanghai stock market turbulence and Jan 2016 circuit-breaker chaos / Shanghai stock market turbulence summer 2015; China slowdown spillovers to regional equities",
            'sourceUrl': "https://www.uscc.gov/sites/default/files/Research/China%E2%80%99s%20Stock%20Market%20Collapse%20and%20Government%E2%80%99s%20Response.pdf",
        },
        {
            'start': "2016-02-01",
            'end': "2016-07-07",
            'title': "有事の円買い・Brexitショック",
            'series': ["usdjpy"],
            'summary': "マイナス金利導入後のリスクオフによる円高が続き、英EU離脱投票で一段の円高に",
            'source': "ドル円は 2016-02-01 の 121.3 円から 2016-07-07 に 100.8 円まで下落。中国株動揺・原油安・マイナス金利導入後のリスクオフによる円高が続き、06-23 の英 EU 離脱投票で一段の円高に",
            'sourceUrl': "https://www.federalreserve.gov/monetarypolicy/2016-07-mpr-part2.htm",
        },
        {
            'start': "2016-08-23",
            'end': "2017-01-19",
            'title': "トランプ景気期待による円安",
            'series': ["usdjpy"],
            'summary': "米大統領選後の景気拡大・財政出動期待でドル高・円安が進行",
            'source': "US election 2016 and reflation trade; dollar strength and yen weakness through year-end",
            'sourceUrl': "https://www.federalreserve.gov/monetarypolicy/2017-02-mpr-part2.htm",
        },
        {
            'start': "2017-11-07",
            'end': "2018-04-10",
            'title': "VIXショック",
            'series': ["sp500", "vix"],
            'summary': "米金利上昇をきっかけに恐怖指数が急騰、ボラティリティ連動商品の損失で株安が増幅",
            'source': "Prolonged low volatility unwind; 5 Feb 2018 VIX spike and inverse-VIX ETP termination / S&P 500 fell from peak 26 Jan 2018 to 8 Feb 2018 trough during the 5 Feb 2018 VIX spike and short-volatility unwind",
            'sourceUrl': "https://en.wikipedia.org/wiki/2018_VIX_event / https://www.bis.org/publications/equity-market-turbulence-5-february-role-exchange-traded-volatility-products",
        },
        {
            'start': "2018-01-23",
            'end': "2018-07-05",
            'title': "2018年の日経調整（円高・米金利上昇）",
            'series': ["nikkei"],
            'summary': "米利上げ継続と貿易摩擦懸念で円高・株安が進行",
            'source': "Nikkei correction amid yen appreciation and rising US Treasury yields in early 2018",
            'sourceUrl': "https://www.federalreserve.gov/monetarypolicy/2018-07-mpr-part2.htm",
        },
        {
            'start': "2018-07-18",
            'end': "2019-01-01",
            'title': "クリスマスショック",
            'series': ["sp500", "vix", "nikkei"],
            'summary': "米利上げと貿易摩擦への懸念で年末にかけて世界株安、クリスマスイブに売りが加速",
            'source': "VIX surge in Q4 2018 amid Fed rate hikes and trade tensions; equity correction into year-end / S&P 500 correction in Q4 2018 amid Fed rate hikes and trade tensions; also called Christmas Eve massacre / 日経平均は 2018-10-02 の 24270 円から 2018-12-25 に 19155 円まで下落。米利上げと貿易摩擦への懸念による年末株安",
            'sourceUrl': "https://www.federalreserve.gov/monetarypolicy/2018-07-mpr-part2.htm",
        },
        {
            'start': "2019-11-25",
            'end': "2020-05-15",
            'title': "コロナショック",
            'series': ["sp500", "vix", "nikkei", "usdjpy", "us10y"],
            'summary': "新型コロナの世界的流行で経済活動が停止、株・原油が急落し金利も低下",
            'source': "VIX spike from late 2019 through COVID-19 market turmoil; peak volatility in March 2020 / S&P 500 peak 19 Feb 2020; trough 23 Mar 2020",
            'sourceUrl': "https://www.federalreservehistory.org/essays/coronavirus-covid-19-pandemic",
        },
        {
            'start': "2021-02-16",
            'end': "2021-08-20",
            'title': "コロナ第5波による日経調整（2021）",
            'series': ["nikkei"],
            'summary': "国内感染再拡大への警戒で日経が調整",
            'source': "Nikkei correction during Japan's fifth COVID-19 wave in 2021 (summer peak of infections; Olympics-period restrictions and supply-chain strain)",
            'sourceUrl': "https://www.imf.org/en/Publications/WEO/Issues/2021/07/27/weo-update-july-2021",
        },
        {
            'start': "2021-12-01",
            'end': "2023-05-01",
            'title': "The Great Tightening",
            'series': ["sp500", "nikkei", "usdjpy", "us10y"],
            'summary': "インフレ高進でFRBが急速利上げ、米金利上昇・ドル高・株安が同時進行",
            'source': "Inflation surge and rapid Fed tightening; global equity bear market 2022 / Inflation surge and Fed hiking cycle from 2022; BOJ YCC kept Japanese yields pinned, widening the US–Japan rate gap. USD/JPY and UST 10Y both advanced in two legs around a mid-year pause. Yen-buying intervention in Sep–Oct 2022 is a separate USD/JPY event, not a driver of the UST move",
            'sourceUrl': "https://www.federalreserve.gov/publications/2022-ar-monetary-policy.htm",
        },
        {
            'start': "2022-09-22",
            'end': "2022-10-24",
            'title': "24年ぶり円買い介入（2022）",
            'series': ["usdjpy"],
            'summary': "145円台への円安進行に対し政府・日銀が24年ぶりの円買い介入を実施",
            'source': "First yen-buying intervention in 24 years on 22 Sep 2022; follow-up around 21–24 Oct 2022",
            'sourceUrl': "https://www.mof.go.jp/english/policy/international_policy/economic_report/",
        },
        {
            'start': "2023-04-05",
            'end': "2023-06-30",
            'title': "植田和男就任後の円安（2023）",
            'series': ["usdjpy"],
            'summary': "金融緩和継続観測で日米金利差が意識され円安が進行",
            'source': "Yen depreciation after BOJ Governor Ueda took office; expectations of continued accommodative policy",
            'sourceUrl': "https://www.bis.org/review/r240503c.htm",
        },
        {
            'start': "2023-07-13",
            'end': "2023-10-20",
            'title': "米国債供給懸念・ハイヤー・フォー・ロンガー（2023）",
            'series': ["us10y"],
            'summary': "国債増発懸念と高金利長期化観測で米長期金利が上昇",
            'source': "Higher-for-longer Fed policy and Treasury supply concerns; 10Y yield rise H2 2023",
            'sourceUrl': "https://www.federalreserve.gov/econres/notes/feds-notes/the-treasury-tantrum-of-2023-20240903.html",
        },
        {
            'start': "2024-05-13",
            'end': "2024-08-07",
            'title': "令和のブラックマンデー",
            'series': ["vix", "nikkei", "usdjpy"],
            'summary': "日銀利上げと米景気後退懸念で円高・株安が連鎖、日経平均が史上最大の下げ幅を記録",
            'source': "Yen carry unwind and global risk-off; VIX spike ahead of the 5 Aug 2024 Nikkei crash / BOJ hike 31 Jul 2024 and yen carry unwind; Nikkei record one-day drop 5 Aug 2024 (also called Reiwa Black Monday)",
            'sourceUrl': "https://www.bis.org/publ/bisbull90.htm",
        },
        {
            'start': "2024-06-18",
            'end': "2024-07-31",
            'title': "円キャリー積み上がりによる円安（2024）",
            'series': ["usdjpy"],
            'summary': "日米金利差を背景に円売り・ドル買い（円キャリー）が膨らみ円安が進行",
            'source': "Yen-funded carry build-up; USD/JPY rose through 160 in June–July 2024 as the US–Japan rate gap stayed wide",
            'sourceUrl': "https://www.bis.org/publ/bisbull90.htm",
        },
        {
            'start': "2024-09-27",
            'end': "2024-12-27",
            'title': "トランプ・トレード",
            'series': ["usdjpy"],
            'summary': "米大統領選でのトランプ氏優勢観測で減税・関税政策を織り込みドル高・株高に",
            'source': "USD/JPY rose from late September 2024 through year-end as Trump election expectations and reflation trades boosted the dollar",
            'sourceUrl': "https://convera.com/blog/foreign-exchange/trump-trade-reverberating-through-markets/",
        },
        {
            'start': "2024-12-12",
            'end': "2025-04-21",
            'title': "トランプ関税ショック（2025）",
            'series': ["sp500", "vix", "nikkei"],
            'summary': "米政権の高関税政策への警戒で世界株安・円高が進行",
            'source': "VIX elevated from late 2024 through the Apr 2025 'Liberation Day' tariff announcements and partial pause / Tariff announcements on Canada, Mexico and China in early 2025; Trump 'Liberation Day' reciprocal tariffs on 2 Apr 2025; S&P 500 correction and partial tariff pause on 9 Apr / Trump 'Liberation Day' reciprocal tariffs announced 2 Apr 2025; global equity crash; Nikkei trough 7 Apr; Trump paused most tariffs 9 Apr",
            'sourceUrl': "https://en.wikipedia.org/wiki/2025_stock_market_crash",
        },
        {
            'start': "2026-01-02",
            'end': "2026-04-02",
            'title': "イラン戦争ショック（2026）",
            'series': ["vix", "nikkei"],
            'summary': "中東情勢の緊迫化で原油高・リスクオフが進行",
            'source': "US–Israel strikes on Iran from late February 2026; oil shock and risk-off drove a sustained VIX spike / US–Israel strikes on Iran from 28 Feb 2026; Hormuz disruption and oil shock; Nikkei was among the hardest-hit major indices",
            'sourceUrl': "https://www.tradingview.com/news/invezz:faaed0905094b:0-from-best-to-worst-how-nikkei-s-2026-rally-collapsed-with-iran-war/",
        },
        {
            'start': "2026-06-25",
            'end': "2026-11-20",
            'title': "キオクシア・コアウィーブ・CXMT・NVIDIAショック",
            'series': ["nikkei"],
            'summary': "夏場はキオクシア主導の半導体株安、10〜11月はNVIDIA急落に連動したAI株売りで日経が下落",
            'source': "日経平均は 2026-06-25 の 72366 円から 2026-11-20 に 56436 円まで下落。夏場はキオクシア主導の半導体株安、10〜11月は NVIDIA ショックに連動した AI 株売り",
            'sourceUrl': "https://www.reuters.com/world/asia-pacific/japans-nikkei-slides-into-correction-zone-tech-selloff-middle-east-conflict-2026-07-17/",
        },
        {
            'start': "2026-10-06",
            'end': "2026-11-20",
            'title': "NVIDIAショック",
            'series': ["sp500", "vix"],
            'summary': "経営混乱でNVIDIA株が約47％急落、AI株売りが指数全体に波及",
            'source': "Nvidia peaked at $239.24 on 6 Oct 2026, then fell ~47% by 20 Nov on leadership turmoil (CEO resignation 12 Nov, reinstated 23 Nov); Nasdaq-100 briefly -20% as AI stocks sold off / Nvidia peaked at $239.24 on 6 Oct 2026, then fell ~47% by 20 Nov on leadership turmoil (CEO resignation 12 Nov, reinstated 23 Nov); VIX spiked to 35.9 on 20 Nov",
            'sourceUrl': "https://www.fool.com/investing/2026/11/29/nvidia-stock-fell-below-usd150-again-even-with-jensen-huang-back-is-it-a-bargain-buy/",
        },
    ]
