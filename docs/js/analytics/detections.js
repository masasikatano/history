/* Pure detection logic: no DOM, no Chart.js, no globals. */
import { SERIES_META } from "../config/series.js";
import { windowSize } from "../models/series.js";

export function detectDrawdowns(points, threshold) {
  const out = [];
  if (!points.length) return out;
  let peak = points[0].value;
  let peakDate = points[0].date;
  let inDd = false;
  let start = null;
  let trough = points[0].value;
  let end = points[0].date;

  const close = () => {
    if (!inDd) return;
    const mag = (peak - trough) / peak;
    if (mag >= threshold) {
      out.push({ start, end, kind: "drawdown", magnitude: mag });
    }
    inDd = false;
  };

  for (const p of points) {
    if (p.value >= peak) {
      close();
      peak = p.value;
      peakDate = p.date;
      trough = p.value;
      continue;
    }
    const dd = (peak - p.value) / peak;
    if (dd >= threshold) {
      if (!inDd) {
        inDd = true;
        start = peakDate;
      }
      if (p.value < trough) trough = p.value;
      end = p.date;
    }
  }
  close();
  return out;
}

export function detectWindowMoves(points, frequency, dailyWindow, absThreshold, kindPct) {
  const w = windowSize(frequency, dailyWindow);
  const out = [];
  if (points.length <= w) return out;

  let open = null;
  const flush = () => {
    if (!open) return;
    out.push(open);
    open = null;
  };

  for (let i = w; i < points.length; i++) {
    const a = points[i - w];
    const b = points[i];
    const change = kindPct ? (b.value - a.value) / a.value : b.value - a.value;
    const hit = Math.abs(change) > absThreshold;
    if (hit) {
      const kind = change > 0 ? "surge" : "drop";
      if (open && open.kind === kind && a.date <= open.end) {
        open.end = b.date;
        if (Math.abs(change) > Math.abs(open.magnitude)) open.magnitude = change;
      } else {
        flush();
        open = { start: a.date, end: b.date, kind, magnitude: change };
      }
    } else {
      flush();
    }
  }
  flush();
  return mergeOverlappingEpisodes(out);
}

export function detectSpikes(points, frequency, dailyWindow, pctThreshold) {
  const w = windowSize(frequency, dailyWindow);
  const out = [];
  if (points.length <= w) return out;

  let open = null;
  const flush = () => {
    if (!open) return;
    out.push(open);
    open = null;
  };

  for (let i = w; i < points.length; i++) {
    const a = points[i - w];
    const b = points[i];
    const change = (b.value - a.value) / a.value;
    if (change > pctThreshold) {
      if (open && a.date <= open.end) {
        open.end = b.date;
        if (change > open.magnitude) open.magnitude = change;
      } else {
        flush();
        open = { start: a.date, end: b.date, kind: "surge", magnitude: change };
      }
    } else {
      flush();
    }
  }
  flush();
  return mergeOverlappingEpisodes(out);
}

/** Same-direction window hits that overlap on the calendar are one episode. */
export function mergeOverlappingEpisodes(episodes) {
  if (episodes.length <= 1) return episodes;
  const sorted = [...episodes].sort((a, b) => a.start.localeCompare(b.start) || a.end.localeCompare(b.end));
  const merged = [];
  for (const ep of sorted) {
    const last = merged[merged.length - 1];
    if (last && last.kind === ep.kind && ep.start <= last.end) {
      if (ep.end > last.end) last.end = ep.end;
      if (Math.abs(ep.magnitude) > Math.abs(last.magnitude)) last.magnitude = ep.magnitude;
    } else {
      merged.push({ ...ep });
    }
  }
  return merged;
}

/** Dispatch by configured series kind. Pure: takes events via titlesOf, defaults to none. */
export function detectSeries(seriesId, points, frequency) {
  const meta = SERIES_META[seriesId];
  if (!meta) return [];
  if (meta.kind === "equity") {
    return detectDrawdowns(points, meta.threshold).map((d) => ({ ...d, series: seriesId }));
  }
  if (meta.kind === "both") {
    return detectWindowMoves(points, frequency, meta.window, meta.threshold, meta.pct).map((d) => ({
      ...d,
      series: seriesId,
    }));
  }
  if (meta.kind === "spike") {
    return detectSpikes(points, frequency, meta.window, meta.threshold).map((d) => ({
      ...d,
      series: seriesId,
    }));
  }
  return [];
}
