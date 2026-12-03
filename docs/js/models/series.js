/* Queries over loaded series data (view window, frequency-aware windows). */
import { VIEW_START, MONTHLY_WINDOW_EQUIV } from "../config/series.js";

export function viewStart(_seriesId) {
  return VIEW_START;
}

export function viewStartMs(seriesId) {
  return Date.parse(viewStart(seriesId));
}

export function inView(endDate, _seriesId) {
  return endDate >= VIEW_START;
}

export function pointsFromView(points, _seriesId) {
  return points.filter((p) => p.date >= VIEW_START);
}

/** Monthly series use a short equivalent window; daily series use the full window. */
export function windowSize(frequency, dailyWindow) {
  return frequency === "monthly" ? MONTHLY_WINDOW_EQUIV : dailyWindow;
}
