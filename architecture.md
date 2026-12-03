# アーキテクチャ

長期マクロ履歴の静的サイト。閲覧時に外部 API は呼ばない。公開ディレクトリは `/docs`（GitHub Pages）。

## データフロー

`FRED / Yahoo Finance` → `scripts/fetch_data.py` → `docs/data/*.json` → `docs/js/*` が描画

- 入口: `scripts/fetch_data.py`（`.env` の `FRED_API_KEY` を使用）
- 系列定義の正本: `scripts/series_config.py`（`SERIES`）
- 取得: `scripts/sources/fred.py`、`scripts/sources/yahoo.py`
- 書出: `scripts/output.py`（`write_series`、`write_meta`、`default_events`）
- 保管: `docs/data/`（6系列＋`events.json`＋`meta.json`）
- 表示: `docs/js/app.js` が読込→検出→描画を統括

## フロントエンド

- `docs/js/config/series.js` — 系列カタログ（順序・種別・単位・閾値）
- `docs/js/models/series.js` — 表示窓・頻度別窓の問合せ
- `docs/js/analytics/detections.js` — 純粋な検出ロジック（DOM・Chart.js 非依存）
- `docs/js/renderers/` — `chart.js`・`timeline.js`・`footer.js`
- `docs/holding.html`＋`docs/js/holding.js` — 保有期間別リターン分布

## データ制約

- 2015-01-01 以降のみ保持。補間・つなぎはしない
- `usdjpy` は土日除外。`jp10y` は月次
- 公表ラグで取得日まで届かないことがある
- `events.json` は既存があれば上書きしない
- 投資助言・売買シグナルは提供しない。表示はスナップショットの公開系列

## テスト

- `python3 -m unittest discover -s tests`（Python）
- `node --test tests/test_detections.mjs`（JS 検出）
