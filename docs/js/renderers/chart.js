/* One-series Chart.js rendering: init, highlight bands, annotation refresh. */
import { SERIES_META } from "../config/series.js";
import { viewStart, viewStartMs, inView, pointsFromView } from "../models/series.js";
import { overlaps } from "./timeline.js";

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

function bandColor(index) {
  return index % 2 === 0 ? "rgba(201, 162, 39, 0.20)" : "rgba(120, 160, 200, 0.18)";
}

export function annotationsFor(seriesId, detections) {
  const anns = {};
  detections.forEach((d, i) => {
    const start = viewStart(seriesId);
    if (d.end < start) return;
    anns[`band${i}`] = {
      type: "box",
      xMin: Math.max(Date.parse(d.start), viewStartMs(seriesId)),
      xMax: Date.parse(d.end),
      backgroundColor: bandColor(i),
      borderWidth: 0,
    };
  });
  return anns;
}

function isoDateFromMs(ms) {
  return new Date(ms).toISOString().slice(0, 10);
}

/** Titles of the detection episode containing `date` (same match as the episode list). */
export function episodeTitlesAtDate(detections, events, seriesId, date) {
  const det = detections.find((d) => d.series === seriesId && d.start <= date && date <= d.end);
  if (!det) {
    return events
      .filter(
        (ev) =>
          (!ev.series || ev.series.length === 0 || ev.series.includes(seriesId)) &&
          date >= ev.start &&
          date <= ev.end
      )
      .map((ev) => ev.title);
  }
  return events
    .filter(
      (ev) =>
        (!ev.series || ev.series.length === 0 || ev.series.includes(det.series)) &&
        overlaps(det.start, det.end, ev.start, ev.end)
    )
    .map((ev) => ev.title);
}

export function renderChart(series, detections, events) {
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
  new Chart(ctx, {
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
        annotation: { annotations: annotationsFor(series.id, detections) },
        tooltip: {
          callbacks: {
            title: (items) => (items.length ? isoDateFromMs(items[0].parsed.x) : ""),
            label: (item) => `${item.parsed.y} ${unit}`,
            afterBody: (items) => {
              if (!items.length) return [];
              const date = isoDateFromMs(items[0].parsed.x);
              return episodeTitlesAtDate(detections, events, series.id, date);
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

