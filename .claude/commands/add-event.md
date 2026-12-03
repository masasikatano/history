# 新たな事件を追加する

`docs/data/events.json` に新たな事件を1件追加し、適切なタイトルと解説を作成する。投資助言は書かない。

## 手順

1. 既存の `events.json` を読み、表記ゆれと期間重複を確認する
2. `docs/data/meta.json` の各系列の `end` を確認し、実測範囲と矛盾しない期間にする
3. 下の形式で1件追加する

```json
{
  "start": "YYYY-MM-DD",
  "end": "YYYY-MM-DD",
  "title": "20文字前後のタイトル",
  "series": ["sp500"],
  "source": "公開情報に基づく事実",
  "sourceUrl": "https://…",
  "summary": "1〜2文の解説"
}
```

## ルール

- `series` は `sp500, nikkei, usdjpy, us10y, jp10y, vix` のみ
- `source` は公開年表・公的資料に基づく。長文解説は置かない
- `summary` に売買示唆・価格予測を書かない
- 追加後は `node --test tests/test_detections.mjs` を実行する
