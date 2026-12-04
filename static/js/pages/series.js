// Series detail: hero, metadata, seasons and their episodes with watch servers.

import { api } from "../api.js";
import { store } from "../store.js";
import { $, html, raw, icons, toast, copy, coverUrl, pct, prefs } from "../ui.js";

const hasServers = (ep) => ep.servers && Object.keys(ep.servers).length > 0;

export function render(view, name) {
  let data = null;
  let seasonIdx = 0;
  let filter = "all";
  let alive = true;

  view.innerHTML = html`
    <a class="back" href="#/library">${icons.back} Library</a>
    <div id="content"><div class="card skeleton" style="height:280px"></div></div>
  `;
  const content = $("#content", view);

  async function load() {
    try {
      data = await api.seriesDetail(name);
      if (alive) draw();
    } catch (e) {
      if (alive) content.innerHTML = html`<div class="card empty"><h3>Couldn't load this series</h3><p>${e.message}</p></div>`;
    }
  }

  function draw() {
    const seasons = data.seasons || [];
    const first = seasons[0] || {};
    const allEps = seasons.flatMap((s) => s.episodes || []);
    const done = allEps.filter(hasServers).length;
    const missing = allEps.length - done;
    const cover = coverUrl(first.local_cover);
    const meta = Object.entries(first.metadata || {});

    seasonIdx = Math.min(seasonIdx, Math.max(0, seasons.length - 1));
    const season = seasons[seasonIdx] || { episodes: [] };
    const eps = (season.episodes || []).filter((ep) =>
      filter === "missing" ? !hasServers(ep) : filter === "complete" ? hasServers(ep) : true);
    const seasonMissing = (season.episodes || []).filter((ep) => !hasServers(ep)).length;

    content.innerHTML = html`
      <section class="card hero">
        ${cover ? raw(`<div class="hero-bg" style="background-image:url('${cover}')"></div>`) : ""}
        <div class="hero-inner">
          <div class="poster">
            <div class="poster-fallback">${icons.film}</div>
            ${cover ? raw(`<img src="${cover}" alt="" onerror="this.remove()" />`) : ""}
          </div>
          <div>
            <h1 dir="auto">${data.name}</h1>
            <div class="hero-stats">
              <span class="badge">${seasons.length} season${seasons.length === 1 ? "" : "s"}</span>
              <span class="badge">${allEps.length} episode${allEps.length === 1 ? "" : "s"}</span>
              <span class="badge badge-ok">${done} extracted</span>
              ${missing ? html`<span class="badge badge-err">${missing} missing</span>` : ""}
            </div>
            <div class="meter ${missing ? "" : "ok"}" style="margin-top:14px;max-width:420px">
              <i style="width:${pct(done, allEps.length)}%"></i>
            </div>
            ${first.story ? html`<p class="hero-story" dir="auto">${first.story}</p>` : ""}
            <div class="row" style="margin-top:18px">
              <button class="btn btn-primary" id="retryMissing" ${raw(missing ? "" : "disabled")}>
                ${icons.refresh} Re-extract missing${missing ? ` (${missing})` : ""}
              </button>
              ${first.series_url ? html`<a class="btn btn-secondary" href="${first.series_url}" target="_blank" rel="noopener">${icons.external} Source page</a>` : ""}
            </div>
            ${meta.length ? html`
              <dl class="meta">
                ${meta.map(([k, v]) => html`<div><dt dir="auto">${k}</dt><dd dir="auto">${v}</dd></div>`)}
              </dl>` : ""}
          </div>
        </div>
      </section>

      <div class="season-head">
        <div class="tabs" id="seasonTabs" style="margin:0;border:0">
          ${seasons.map((s, i) => html`
            <button data-i="${i}" class="${i === seasonIdx ? "active" : ""}" dir="auto">${s.season_name || s.folder}</button>`)}
        </div>
        <div class="segmented" id="epFilter">
          ${[["all", "All"], ["missing", `Missing${seasonMissing ? ` (${seasonMissing})` : ""}`], ["complete", "Complete"]].map(([v, label]) =>
            html`<button data-v="${v}" class="${filter === v ? "active" : ""}">${label}</button>`)}
        </div>
      </div>

      <section class="card">
        <div class="episodes">
          ${eps.length ? eps.map((ep) => episodeRow(ep)) : html`<div class="empty">No episodes match this filter.</div>`}
        </div>
      </section>
    `;
  }

  function episodeRow(ep) {
    const servers = Object.entries(ep.servers || {});
    const missing = servers.length === 0;
    return html`
      <article class="episode ${missing ? "missing" : ""}">
        <div class="ep-num">${ep.episode || "–"}</div>
        <div style="min-width:0">
          <div class="ep-title" dir="auto">${ep.title || `Episode ${ep.episode}`}</div>
          <div class="ep-info">
            ${ep.duration ? html`<span>${icons.clock}${ep.duration}</span>` : ""}
            <span>${icons.server}${servers.length} server${servers.length === 1 ? "" : "s"}</span>
            ${ep.url ? html`<a href="${ep.url}" target="_blank" rel="noopener" class="muted">Episode page</a>` : ""}
          </div>
          ${missing
            ? html`<div class="ep-info" style="color:var(--err);margin-top:10px">No servers extracted yet</div>`
            : html`<div class="servers">
                ${servers.map(([host, url]) => html`
                  <span class="server">
                    <a href="${url}" target="_blank" rel="noopener">${host}</a>
                    <button data-copy="${url}" title="Copy link" aria-label="Copy ${host} link">${icons.copy}</button>
                  </span>`)}
              </div>`}
        </div>
        <div class="ep-actions">
          <button class="btn ${missing ? "btn-primary" : "btn-ghost"} btn-sm" data-retry="${ep.url || ""}">
            ${icons.refresh} Retry
          </button>
        </div>
      </article>`;
  }

  // One delegated listener covers everything rendered by draw().
  content.addEventListener("click", async (e) => {
    const t = e.target.closest("button");
    if (!t || t.disabled) return;

    if (t.dataset.copy) return copy(t.dataset.copy);

    if (t.dataset.i !== undefined && t.closest("#seasonTabs")) {
      seasonIdx = +t.dataset.i;
      return draw();
    }

    if (t.dataset.v && t.closest("#epFilter")) {
      filter = t.dataset.v;
      return draw();
    }

    if (t.dataset.retry !== undefined) {
      const season = data.seasons[seasonIdx];
      t.disabled = true;
      t.innerHTML = "Working…";
      try {
        const res = await api.retryEpisode(data.name, season.folder, t.dataset.retry);
        const n = Object.keys(res.episode?.servers || {}).length;
        toast(n ? `Found ${n} servers` : "Still no servers for this episode", n ? "ok" : "err");
        store.refreshLibrary(); // triggers a reload of this page's data below
      } catch (err) {
        toast(err.message, "err");
        t.disabled = false;
        t.innerHTML = `${icons.refresh} Retry`;
      }
      return;
    }

    if (t.id === "retryMissing") {
      try {
        const { workers } = prefs.get("jobSettings", { workers: 6 });
        await api.start({ mode: "retry_series", series_url: data.name, workers, skip_existing: true });
        toast("Re-extraction started", "ok");
        location.hash = "#/dashboard";
      } catch (err) {
        toast(err.message, "err");
      }
    }
  });

  load();

  // Refresh when a background job finishes so new servers show up.
  const off = store.on("library", () => alive && data && load());
  return () => { alive = false; off(); };
}
