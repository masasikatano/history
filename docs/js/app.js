/* Orchestrator: load → detect → render. All logic lives in modules. */
import { SERIES_ORDER } from "./config/series.js";
import { pointsFromView } from "./models/series.js";
import { detectSeries } from "./analytics/detections.js";
import { renderChart } from "./renderers/chart.js";
import { renderTimeline } from "./renderers/timeline.js";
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
  const seriesNames = Object.fromEntries(meta.sources.map((s) => [s.id, s.name]));
  renderTimeline(events, seriesNames);

  for (const id of SERIES_ORDER) {
    const series = await loadJson(`data/${id}.json`);
    const dets = detectSeries(id, pointsFromView(series.points, id), series.frequency);
    renderChart(series, dets, events);
  }
}

main().catch((err) => {
  document.getElementById("charts").textContent = `読み込みに失敗しました: ${err.message}`;
});
