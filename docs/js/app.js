/* Orchestrator: load → detect → render. All logic lives in modules. */
import { SERIES_ORDER } from "./config/series.js";
import { pointsFromView } from "./models/series.js";
import { detectSeries } from "./analytics/detections.js";
import { renderChart, refreshBands } from "./renderers/chart.js";
import { renderTimeline, getActiveEvent } from "./renderers/timeline.js";
import { renderFooter } from "./renderers/footer.js";

async function loadJson(path) {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`failed to load ${path}`);
  return res.json();
}

async function main() {
  const meta = await loadJson("data/meta.json");
  const events = await loadJson("data/events.json");
  renderFooter(meta);

  const detectionsBySeries = {};
  const onSelect = () => refreshBands(SERIES_ORDER, detectionsBySeries, getActiveEvent());
  renderTimeline(events, onSelect);

  for (const id of SERIES_ORDER) {
    const series = await loadJson(`data/${id}.json`);
    const dets = detectSeries(id, pointsFromView(series.points, id), series.frequency);
    detectionsBySeries[id] = dets;
    renderChart(series, dets, events, getActiveEvent());
  }
}

main().catch((err) => {
  document.getElementById("charts").textContent = `読み込みに失敗しました: ${err.message}`;
});
