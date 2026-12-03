// Offline tests for pure detection logic (node --test).
import { describe, it } from "node:test";
import assert from "node:assert/strict";
import {
  detectDrawdowns,
  detectWindowMoves,
  detectSpikes,
  mergeOverlappingEpisodes,
  detectSeries,
} from "../docs/js/analytics/detections.js";
import { episodeTitlesAtDate } from "../docs/js/renderers/chart.js";

const day = (n) => `2020-01-${String(n).padStart(2, "0")}`;
const pts = (values, start = 1) => values.map((value, i) => ({ date: day(start + i), value }));

describe("detectDrawdowns", () => {
  it("flags a 10%+ peak-to-trough fall", () => {
    const dets = detectDrawdowns(pts([100, 105, 94, 90, 106]), 0.1);
    assert.equal(dets.length, 1);
    assert.equal(dets[0].kind, "drawdown");
    assert.equal(dets[0].start, "2020-01-02");
  });

  it("ignores shallow dips and empty input", () => {
    assert.deepEqual(detectDrawdowns(pts([100, 97, 101]), 0.1), []);
    assert.deepEqual(detectDrawdowns([], 0.1), []);
  });
});

describe("detectWindowMoves", () => {
  it("flags a >10% 2-day move and merges same-direction overlaps", () => {
    // window=2: compare i-2 vs i. 100 -> 112 at i=2 (surge), 100 -> 115 at i=3 (surge, overlaps).
    const dets = detectWindowMoves(pts([100, 100, 112, 115, 116]), "daily", 2, 0.1, true);
    assert.equal(dets.length, 1);
    assert.equal(dets[0].kind, "surge");
  });

  it("keeps opposite directions separate", () => {
    const dets = detectWindowMoves(pts([100, 100, 112, 100, 88]), "daily", 2, 0.1, true);
    assert.ok(dets.some((d) => d.kind === "surge"));
    assert.ok(dets.some((d) => d.kind === "drop"));
  });
});

describe("detectSpikes", () => {
  it("flags upward spikes only", () => {
    const up = detectSpikes(pts([10, 10, 10, 25]), "daily", 3, 1.0);
    assert.equal(up.length, 1);
    const down = detectSpikes(pts([25, 25, 25, 10]), "daily", 3, 1.0);
    assert.deepEqual(down, []);
  });
});

describe("mergeOverlappingEpisodes", () => {
  it("merges same-kind overlaps, keeps disjoint ones", () => {
    const merged = mergeOverlappingEpisodes([
      { start: "2020-01-01", end: "2020-01-10", kind: "surge", magnitude: 0.2 },
      { start: "2020-01-05", end: "2020-01-15", kind: "surge", magnitude: 0.3 },
      { start: "2020-02-01", end: "2020-02-05", kind: "surge", magnitude: 0.2 },
    ]);
    assert.equal(merged.length, 2);
    assert.equal(merged[0].end, "2020-01-15");
    assert.equal(merged[0].magnitude, 0.3);
  });
});

describe("detectSeries", () => {
  it("dispatches by configured kind", () => {
    const eq = detectSeries("sp500", pts([100, 105, 90, 106]), "daily");
    assert.equal(eq.length, 1);
    assert.equal(eq[0].series, "sp500");
    const fx = detectSeries(
      "usdjpy",
      pts([100, ...Array(60).fill(100), 115]),
      "daily"
    );
    assert.equal(fx.length, 1);
    assert.equal(fx[0].series, "usdjpy");
    assert.deepEqual(detectSeries("unknown", pts([1, 2]), "daily"), []);
  });
});

describe("episodeTitlesAtDate", () => {
  const dets = [{ start: "2018-10-02", end: "2020-07-31", kind: "drawdown", magnitude: 0.3, series: "nikkei" }];
  const events = [
    { start: "2018-10-02", end: "2019-01-01", title: "クリスマスショック", series: ["nikkei"] },
    { start: "2020-02-19", end: "2020-03-23", title: "コロナショック", series: ["nikkei"] },
  ];

  it("shows episode titles anywhere inside the band", () => {
    // Mid-2019: inside the episode but outside every event period.
    assert.deepEqual(episodeTitlesAtDate(dets, events, "nikkei", "2019-06-01"), [
      "クリスマスショック",
      "コロナショック",
    ]);
  });

  it("falls back to date match outside episodes", () => {
    const later = [
      ...events,
      { start: "2021-01-01", end: "2021-12-31", title: "年明けの何か", series: ["nikkei"] },
    ];
    assert.deepEqual(episodeTitlesAtDate(dets, later, "nikkei", "2021-06-01"), ["年明けの何か"]);
    assert.deepEqual(episodeTitlesAtDate(dets, events, "nikkei", "2021-06-01"), []);
  });

  it("ignores other series", () => {
    assert.deepEqual(episodeTitlesAtDate(dets, events, "sp500", "2019-06-01"), []);
  });
});
