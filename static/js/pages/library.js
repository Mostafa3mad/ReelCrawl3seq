// Library: searchable, filterable grid of downloaded series.

import { store } from "../store.js";
import { $, html, raw, icons, coverUrl, pct } from "../ui.js";

// Kept at module level so the view is restored when coming back from a series.
const state = { q: "", status: "all", sort: "name", perPage: 24, page: 1 };

const SORTS = {
  name: (a, b) => a.name.localeCompare(b.name, "ar"),
  progress: (a, b) => pct(a.total_with_servers, a.total_episodes) - pct(b.total_with_servers, b.total_episodes),
  episodes: (a, b) => b.total_episodes - a.total_episodes,
};

const isComplete = (s) => s.total_episodes > 0 && s.total_with_servers === s.total_episodes;

export function render(view) {
  view.innerHTML = html`
    <header class="page-head">
      <div>
        <h1>Library</h1>
        <p id="libSummary">Loading…</p>
      </div>
      <button class="btn btn-secondary" id="refreshBtn">${icons.refresh} Refresh</button>
    </header>

    <div class="toolbar">
      <label class="search">
        ${icons.search}
        <input class="input" id="q" type="search" placeholder="Search series or seasons…" value="${state.q}" autocomplete="off" />
      </label>
      <div class="segmented" id="statusSeg">
        ${[["all", "All"], ["complete", "Complete"], ["pending", "Pending"]].map(([v, label]) =>
          html`<button data-v="${v}" class="${state.status === v ? "active" : ""}">${label}</button>`)}
      </div>
      <select class="select" id="sort" aria-label="Sort">
        <option value="name">Sort: Name</option>
        <option value="progress">Sort: Least complete</option>
        <option value="episodes">Sort: Most episodes</option>
      </select>
      <select class="select" id="perPage" aria-label="Per page">
        <option value="12">12 / page</option>
        <option value="24">24 / page</option>
        <option value="48">48 / page</option>
      </select>
    </div>

    <div id="grid"></div>
    <nav class="pager" id="pager" hidden></nav>
  `;

  $("#sort", view).value = state.sort;
  $("#perPage", view).value = String(state.perPage);

  const update = (patch) => {
    Object.assign(state, patch);
    draw();
  };

  $("#q", view).addEventListener("input", (e) => update({ q: e.target.value, page: 1 }));
  $("#sort", view).addEventListener("change", (e) => update({ sort: e.target.value, page: 1 }));
  $("#perPage", view).addEventListener("change", (e) => update({ perPage: +e.target.value, page: 1 }));
  $("#statusSeg", view).addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    [...b.parentElement.children].forEach((x) => x.classList.toggle("active", x === b));
    update({ status: b.dataset.v, page: 1 });
  });
  $("#refreshBtn", view).addEventListener("click", () => store.refreshLibrary());
  $("#pager", view).addEventListener("click", (e) => {
    const b = e.target.closest("button[data-p]");
    if (!b) return;
    update({ page: +b.dataset.p });
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  function draw() {
    const all = store.library;
    const q = state.q.trim().toLowerCase();

    const list = all
      .filter((s) => {
        if (state.status === "complete" && !isComplete(s)) return false;
        if (state.status === "pending" && isComplete(s)) return false;
        if (!q) return true;
        return s.name.toLowerCase().includes(q)
          || s.seasons.some((se) => (se.season_name || se.folder || "").toLowerCase().includes(q));
      })
      .sort(SORTS[state.sort]);

    const completeCount = all.filter(isComplete).length;
    $("#libSummary", view).textContent = store.libraryLoaded
      ? `${all.length} series · ${completeCount} complete · ${all.length - completeCount} pending`
      : "Loading…";

    const pages = Math.max(1, Math.ceil(list.length / state.perPage));
    state.page = Math.min(state.page, pages);
    const start = (state.page - 1) * state.perPage;
    const items = list.slice(start, start + state.perPage);

    const grid = $("#grid", view);
    if (!store.libraryLoaded) {
      grid.className = "grid";
      grid.innerHTML = Array.from({ length: 8 }, () =>
        `<div class="tile"><div class="poster skeleton"></div><div class="skeleton" style="height:14px;width:70%"></div></div>`).join("");
    } else if (!items.length) {
      grid.className = "";
      grid.innerHTML = html`<div class="card empty">
        <h3>${all.length ? "No series match your filters" : "Your library is empty"}</h3>
        <p>${all.length ? "Try a different search or filter." : "Run the pipeline from the Dashboard to download series."}</p>
      </div>`;
    } else {
      grid.className = "grid";
      grid.innerHTML = items.map(tile).join("");
    }

    const pager = $("#pager", view);
    pager.hidden = list.length <= state.perPage;
    if (!pager.hidden) pager.innerHTML = pagerHtml(state.page, pages, start, items.length, list.length);
  }

  draw();
  return store.on("library", draw);
}

function tile(s) {
  const done = isComplete(s);
  const p = pct(s.total_with_servers, s.total_episodes);
  const seasons = s.seasons.length;
  return html`
    <a class="tile" href="#/series/${encodeURIComponent(s.name)}">
      <div class="poster">
        <div class="poster-fallback">${icons.film}</div>
        ${s.cover ? raw(`<img src="${coverUrl(s.cover)}" alt="" loading="lazy" onerror="this.remove()" />`) : ""}
        <span class="badge ${done ? "badge-ok" : ""}">${done ? "Complete" : `${p}%`}</span>
      </div>
      <div>
        <div class="tile-title" dir="auto">${s.name}</div>
        <div class="tile-meta">
          <span>${seasons} season${seasons === 1 ? "" : "s"}</span>
          <span>${s.total_with_servers}/${s.total_episodes} eps</span>
        </div>
      </div>
      <div class="meter ${done ? "ok" : ""}"><i style="width:${p}%"></i></div>
    </a>`;
}

function pagerHtml(page, pages, start, shown, total) {
  const nums = [];
  for (let p = 1; p <= pages; p++) {
    if (p === 1 || p === pages || Math.abs(p - page) <= 1) nums.push(p);
    else if (nums[nums.length - 1] !== "…") nums.push("…");
  }
  const btn = (p, label, disabled = false, active = false) =>
    `<button class="btn btn-secondary btn-sm ${active ? "active" : ""}" data-p="${p}" ${disabled ? "disabled" : ""}>${label}</button>`;
  return `
    <span class="muted">Showing ${start + 1}–${start + shown} of ${total}</span>
    <div class="pager-btns">
      ${btn(page - 1, "Previous", page <= 1)}
      ${nums.map((n) => (n === "…" ? `<span class="muted" style="padding:4px 6px">…</span>` : btn(n, n, false, n === page))).join("")}
      ${btn(page + 1, "Next", page >= pages)}
    </div>`;
}
