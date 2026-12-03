/* Event timeline list: titles, summaries, and series tags linking to charts. */
import { SERIES_ORDER } from "../config/series.js";
import { inView } from "../models/series.js";

export function overlaps(aStart, aEnd, bStart, bEnd) {
  return aStart <= bEnd && bStart <= aEnd;
}

function tagsFor(ev, seriesNames) {
  const ids = (ev.series || []).filter((id) => seriesNames[id]);
  const ordered = [...ids].sort(
    (a, b) => SERIES_ORDER.indexOf(a) - SERIES_ORDER.indexOf(b)
  );
  return ordered
    .map((id) => `<a class="tag" href="#chart-${id}">${seriesNames[id]}</a>`)
    .join(" ");
}

export function renderTimeline(events, seriesNames = {}) {
  const list = document.getElementById("event-list");
  list.innerHTML = "";
  const sorted = [...events].filter((ev) => inView(ev.end)).sort((a, b) => a.start.localeCompare(b.start));
  sorted.forEach((ev) => {
    const li = document.createElement("li");
    const tags = tagsFor(ev, seriesNames);
    li.innerHTML =
      (tags ? `<span class="tags">${tags}</span>` : "") +
      `<span class="when">${ev.start} 〜 ${ev.end}</span>${ev.title}` +
      (ev.summary ? `<span class="summary">${ev.summary}</span>` : "");
    list.appendChild(li);
  });
}
