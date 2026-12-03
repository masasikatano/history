---
name: market-events
description: 相場系列を公開ソースの最新値に更新し、新たな事件が現れた場合に適切なタイトルと解説を作成する
---

# Market Events スキル

歴史学習用静的サイト（`docs/` 公開、外部 API 呼び出しなし）のためのスキル。
相場系列の更新と、事件（`docs/data/events.json`）の追加を扱う。投資助言はしない。

## 相場系列の更新

対象（`scripts/series_config.py` が正本、`docs/data/meta.json` に反映）:

- `sp500` — Yahoo `^GSPC`、日次
- `nikkei` — FRED `NIKKEI225`、日次
- `usdjpy` — Yahoo `JPY=X`、日次（土日除外）
- `us10y` — FRED `DGS10`、日次
- `jp10y` — FRED `IRLTLT01JPM156N`、月次
- `vix` — FRED `VIXCLS`、日次

ルール:

- 保管データは 2015-01-01 以降のみ。補間・つなぎはしない
- 月次系列（jp10y）と FRED 日次は公表ラグで取得日まで届かないことがある。正常
- `events.json` が既にあれば残す。無いときだけ既定リストを書く

手順:

1. リポジトリ直下の `.env` に `FRED_API_KEY` があることを確認する（中身は読まない・表示しない）
2. `python3 scripts/fetch_data.py` を実行する
3. 標準出力の `start → end` と `docs/data/meta.json` の `snapshotDate` を確認する
4. `python3 -m unittest discover -s tests` を実行する

## 新たな事件の追加

`docs/data/events.json` の1件の形:

```json
{
  "start": "2026-10-06",
  "end": "2026-11-20",
  "title": "NVIDIAショック",
  "series": ["sp500", "vix"],
  "source": "事実の根拠（公開情報のみ）",
  "sourceUrl": "https://…",
  "summary": "1〜2文の解説。断定は避け、発生した事実のみ"
}
```

タイトルと解説の作り方:

1. 既存 `events.json` の表記ゆれを確認し、命名（○○ショック等）を合わせる
2. `title` は20文字前後。固有名詞＋事象で付ける
3. `series` は実際に動いた系列 ID のみ（`sp500, nikkei, usdjpy, us10y, jp10y, vix`）
4. `source` は Federal Reserve History、FRED 解説、IMF、BIS 等の公開年表・公的資料に基づく概算区間とする。長文解説は置かない
5. `summary` は投資助言・売買示唆を含めない。価格の断定予測を書かない
6. 日付は系列データの実測範囲と矛盾させない（`meta.json` の `end` を参照）

追加後は `node --test tests/test_detections.mjs` が通ることを確認する。
