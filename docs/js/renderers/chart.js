/* One-series Chart.js rendering: init, highlight bands, annotation refresh. */
import { SERIES_META } from "../config/series.js";
import { viewStart, viewStartMs, inView, pointsFromView } from "../models/series.js";
import { overlaps } from "./timeline.js";

const charts = {};

export function formatMag(seriesId, mag, kind, frequency) {
  const meta = SERIES_META[seriesId];
  if (!meta) return String(mag);
  if (meta.kind === "equity") {
    return `ピーク比 −${(mag * 100).toFixed(1)}%`;
  }
  if (meta.kind === "spike" || meta.pct) {
    const sign = mag > 0 ? "+" : "";
    return `約60営業日で ${sign}${(mag * 100).toFixed(1)}%`;
  }
  const windowLabel = frequency === "monthly" ? "約3ヶ月で" : "約60営業日で";
  const bp = mag * 100;
  const sign = bp > 0 ? "+" : "";
  return `${windowLabel} ${sign}${bp.toFixed(0)}bp`;
}

function bandColor(index, active) {
  if (active) return "rgba(220, 80, 70, 0.32)";
  return index % 2 === 0 ? "rgba(201, 162, 39, 0.20)" : "rgba(120, 160, 200, 0.18)";
}

export function annotationsFor(seriesId, detections, activeEvent) {
  const anns = {};
  detections.forEach((d, i) => {
    const highlight =
      activeEvent &&
      overlaps(d.start, d.end, activeEvent.start, activeEvent.end) &&
      (!activeEvent.series || activeEvent.series.length === 0 || activeEvent.series.includes(seriesId));
    const start = viewStart(seriesId);
    if (d.end < start) return;
    anns[`band${i}`] = {
      type: "box",
      xMin: Math.max(Date.parse(d.start), viewStartMs(seriesId)),
      xMax: Date.parse(d.end),
      backgroundColor: bandColor(i, highlight),
      borderWidth: 0,
    };
  });
  return anns;
}

function isoDateFromMs(ms) {
  return new Date(ms).toISOString().slice(0, 10);
}

export function renderChart(series, detections, events, activeEvent) {
  const host = document.getElementById("charts");
  const block = document.createElement("article");
  block.className = "chart-block";
  block.id = `chart-${series.id}`;
  const visible = pointsFromView(series.points, series.id);
  const start = viewStart(series.id);
  const end = visible[visible.length - 1]?.date ?? series.points[series.points.length - 1]?.date ?? "—";
  const freqLabel = series.frequency === "daily" ? "日次" : "月次";
  block.innerHTML = `
    <h2>${series.name}</h2>
    <p class="meta-line">表示 ${start} 〜 ${end} ／ ${freqLabel} ／ ${series.source}</p>
    <div class="chart-wrap"><canvas id="cv-${series.id}"></canvas></div>
    <ul class="episodes" id="ep-${series.id}"></ul>
  `;
  host.appendChild(block);

  const ep = block.querySelector(`#ep-${series.id}`);
  detections
    .filter((d) => inView(d.end, series.id))
    .forEach((d) => {
      const titles = events.filter(
        (ev) =>
          (!ev.series || ev.series.length === 0 || ev.series.includes(d.series)) &&
          overlaps(d.start, d.end, ev.start, ev.end)
      );
      const li = document.createElement("li");
      if (titles.length) {
        li.textContent = `${d.start}〜${d.end} ${formatMag(series.id, d.magnitude, d.kind, series.frequency)} — ${titles.map((t) => t.title).join("、")}`;
      } else {
        li.className = "unannotated";
        li.textContent = `${d.start}〜${d.end} ${formatMag(series.id, d.magnitude, d.kind, series.frequency)} — 未注釈`;
      }
      ep.appendChild(li);
    });

  const ctx = document.getElementById(`cv-${series.id}`);
  const unit = SERIES_META[series.id]?.unit ?? "指数";
  charts[series.id] = new Chart(ctx, {
    type: "line",
    data: {
      datasets: [
        {
          label: series.name,
          data: visible.map((p) => ({ x: Date.parse(p.date), y: p.value })),
          borderColor: "#8ec8ff",
          backgroundColor: "transparent",
          borderWidth: 1.4,
          pointRadius: 0,
          tension: 0,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      parsing: false,
      interaction: { mode: "nearest", axis: "x", intersect: false },
      plugins: {
        legend: { display: false },
        annotation: { annotations: annotationsFor(series.id, detections, activeEvent) },
        tooltip: {
          callbacks: {
            title: (items) => (items.length ? isoDateFromMs(items[0].parsed.x) : ""),
            label: (item) => `${item.parsed.y} ${unit}`,
            afterBody: (items) => {
              if (!items.length) return [];
              const date = isoDateFromMs(items[0].parsed.x);
              return events
                .filter(
                  (ev) =>
                    (!ev.series || ev.series.length === 0 || ev.series.includes(series.id)) &&
                    date >= ev.start &&
                    date <= ev.end
                )
                .map((ev) => ev.title);
            },
          },
        },
      },
      scales: {
        x: {
          type: "time",
          min: viewStartMs(series.id),
          time: { unit: "year" },
          ticks: { color: "#93a1b0", maxRotation: 0 },
          grid: { color: "#2a3542" },
        },
        y: {
          ticks: { color: "#93a1b0" },
          grid: { color: "#2a3542" },
          title: { display: true, text: unit, color: "#93a1b0" },
        },
      },
    },
  });
}

export function refreshBands(seriesIds, detectionsBySeries, activeEvent) {
  for (const id of seriesIds) {
    const chart = charts[id];
    if (!chart) continue;
    chart.options.plugins.annotation.annotations = annotationsFor(id, detectionsBySeries[id] || [], activeEvent);
    chart.update("none");
  }
}
