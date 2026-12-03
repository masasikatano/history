# 相場データを最新に更新する

`scripts/series_config.py` を正本として、`docs/data/*.json` と `docs/data/meta.json` を公開ソースの最新値に更新する。補間・つなぎはしない。2015年より前の点は捨てる。

## 手順

1. `.env` に `FRED_API_KEY` があることを確認する（中身は表示しない）
2. `python3 scripts/fetch_data.py` を実行する
3. 出力の `start → end` と `meta.json` の `snapshotDate` を確認する
4. `python3 -m unittest discover -s tests` を実行する

## 注意

- `events.json` が既にあれば残す
- 月次系列と FRED 日次は公表ラグで取得日まで届かないことがある
- `docs/data/` の変更をコミットして push すると GitHub Pages に反映される
