/* Event timeline list: plain titles (no click-to-highlight). */
import { inView } from "../models/series.js";

export function overlaps(aStart, aEnd, bStart, bEnd) {
  return aStart <= bEnd && bStart <= aEnd;
}

export function renderTimeline(events) {
  const list = document.getElementById("event-list");
  list.innerHTML = "";
  const sorted = [...events].filter((ev) => inView(ev.end)).sort((a, b) => a.start.localeCompare(b.start));
  sorted.forEach((ev) => {
    const li = document.createElement("li");
    li.innerHTML =
      `<span class="when">${ev.start} 〜 ${ev.end}</span>${ev.title}` +
      (ev.summary ? `<span class="summary">${ev.summary}</span>` : "");
    list.appendChild(li);
  });
}
