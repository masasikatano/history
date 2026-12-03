/* Event timeline list: rendering and click-to-highlight state. */
import { inView } from "../models/series.js";

export function overlaps(aStart, aEnd, bStart, bEnd) {
  return aStart <= bEnd && bStart <= aEnd;
}

let activeEvent = null;

export function getActiveEvent() {
  return activeEvent;
}

export function renderTimeline(events, onSelect) {
  const list = document.getElementById("event-list");
  list.innerHTML = "";
  const sorted = [...events].filter((ev) => inView(ev.end)).sort((a, b) => a.start.localeCompare(b.start));
  sorted.forEach((ev) => {
    const li = document.createElement("li");
    const btn = document.createElement("button");
    btn.type = "button";
    btn.innerHTML = `<span class="when">${ev.start} 〜 ${ev.end}</span>${ev.title}`;
    btn.addEventListener("click", () => {
      const same = activeEvent && activeEvent.title === ev.title && activeEvent.start === ev.start;
      activeEvent = same ? null : ev;
      list.querySelectorAll("button").forEach((b) => b.classList.remove("active"));
      if (!same) btn.classList.add("active");
      onSelect(activeEvent);
    });
    li.appendChild(btn);
    list.appendChild(li);
  });
}
