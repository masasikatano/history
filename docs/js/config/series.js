/* Series catalog: order, kind, unit, detection params. Single source of truth. */

export const SERIES_ORDER = ["sp500", "vix", "nikkei", "usdjpy", "us10y", "jp10y"];

export const VIEW_START = "2015-01-01";

// kind: "equity" = peak-drawdown; "both" = two-sided window move; "spike" = upward-only window move.
// threshold: drawdown ratio / window change ratio / bp value. pct selects ratio vs bp comparison.
export const SERIES_META = {
  sp500: { kind: "equity", unit: "指数", threshold: 0.1 },
  vix: { kind: "spike", unit: "指数", window: 60, threshold: 1.0 },
  nikkei: { kind: "equity", unit: "指数", threshold: 0.1 },
  usdjpy: { kind: "both", unit: "円/ドル", window: 60, threshold: 0.1, pct: true },
  us10y: { kind: "both", unit: "％", window: 60, threshold: 1.0, pct: false },
  jp10y: { kind: "both", unit: "％", window: 60, threshold: 1.0, pct: false },
};

export const MONTHLY_WINDOW_EQUIV = 3;
