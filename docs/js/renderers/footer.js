/* Footer: snapshot line and per-series table. */

export function renderFooter(meta) {
  document.getElementById("snapshot-line").textContent =
    `データ取得日（スナップショット）: ${meta.snapshotDate}。表示・保管データは 2015年以降。`;
  const tbody = document.querySelector("#series-table tbody");
  tbody.innerHTML = "";
  meta.sources.forEach((s) => {
    const tr = document.createElement("tr");
    const freq = s.frequency === "daily" ? "日次" : "月次";
    tr.innerHTML = `
      <td>${s.name}</td>
      <td>${s.start}</td>
      <td>${s.end}</td>
      <td>${freq}</td>
      <td><a href="${s.sourceUrl}">${s.source}</a></td>
    `;
    tbody.appendChild(tr);
  });
}
