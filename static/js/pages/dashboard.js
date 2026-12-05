// Dashboard: job KPIs, pipeline controls, live console.

import { api } from "../api.js";
import { store } from "../store.js";
import { $, $$, html, raw, esc, icons, toast, confirmDialog, formatElapsed, prefs } from "../ui.js";

const STEPS = [
  { mode: "sitemap", title: "Fetch sitemap", desc: "Collect every series URL from the site" },
  { mode: "episodes", title: "Fetch series", desc: "Seasons, episodes, covers and details" },
  { mode: "servers", title: "Extract servers", desc: "Watch-server links for each episode" },
];

let logFilter = "all";

export function render(view) {
  const settings = prefs.get("jobSettings", { workers: 6, skip_existing: true });

  view.innerHTML = html`
    <header class="page-head">
      <div>
        <h1>Dashboard</h1>
        <p>Run the extraction pipeline and follow it live.</p>
      </div>
    </header>

    <section class="kpis">
      <div class="card kpi">
        <div class="kpi-label">Progress</div>
        <div class="kpi-value" data-k="percent">0%</div>
        <div class="kpi-sub" data-k="stage">Waiting to start</div>
      </div>
      <div class="card kpi">
        <div class="kpi-label">Processed</div>
        <div class="kpi-value" data-k="count">0 / 0</div>
        <div class="kpi-sub" data-k="workers">6 threads</div>
      </div>
      <div class="card kpi">
        <div class="kpi-label">Succeeded</div>
        <div class="kpi-value ok" data-k="ok">0</div>
        <div class="kpi-sub">Items completed</div>
      </div>
      <div class="card kpi">
        <div class="kpi-label">Failed</div>
        <div class="kpi-value err" data-k="fail">0</div>
        <div class="kpi-sub" data-k="elapsed">Elapsed 0s</div>
      </div>
    </section>

    <section class="card progress-card">
      <div class="row">
        <strong data-k="mode">No active task</strong>
        <span class="muted" data-k="percent2">0%</span>
      </div>
      <div class="meter"><i data-k="bar" style="width:0%"></i></div>
    </section>

    <div class="dash-grid">
      <div class="dash-col">
        <section class="card">
          <div class="card-head">
            <div><h2>Single series</h2><p>Extract one series by its URL.</p></div>
          </div>
          <form class="card-body row" id="singleForm">
            <input class="input grow" id="singleUrl" type="url" required autocomplete="off"
                   placeholder="https://u.3seq.cam/video/series/…" />
            <button class="btn btn-primary" data-busy>${icons.bolt} Extract</button>
          </form>
        </section>

        <section class="card">
          <div class="card-head">
            <div><h2>Batch pipeline</h2><p>Run steps one by one, or all at once.</p></div>
            <div class="card-actions">
              <button class="btn btn-ghost btn-sm" id="dedupeBtn" data-busy title="Merge folders of the same show (same season_id) into one">Merge duplicates</button>
              <button class="btn btn-ghost btn-sm" id="resetBtn" data-busy title="Clear the saved resume checkpoint">Reset checkpoint</button>
            </div>
          </div>
          <div class="card-body">
            <div class="settings">
              <label class="field"><span>Threads</span>
                <input class="input" id="workers" type="number" min="1" max="20" value="${settings.workers}" />
              </label>
              <label class="field"><span>Limit</span>
                <input class="input" id="limit" type="number" min="1" placeholder="No limit" />
              </label>
              <label class="check">
                <input type="checkbox" id="skipExisting" ${raw(settings.skip_existing ? "checked" : "")} />
                Skip items already done (resume)
              </label>
            </div>

            <div class="steps">
              ${STEPS.map((s, i) => html`
                <div class="step">
                  <span class="step-num">${i + 1}</span>
                  <span class="step-text"><strong>${s.title}</strong><small>${s.desc}</small></span>
                  <button class="btn btn-secondary btn-sm" data-mode="${s.mode}" data-busy>${icons.play} Run</button>
                </div>`)}
            </div>
            <button class="btn btn-primary btn-block" style="margin-top:12px" data-mode="full" data-busy>
              ${icons.play} Run full pipeline
            </button>

            <div class="controls">
              <button class="btn btn-secondary" data-ctrl="pause">${icons.pause} Pause</button>
              <button class="btn btn-secondary" data-ctrl="resume">${icons.play} Resume</button>
              <button class="btn btn-danger" data-ctrl="stop">${icons.stop} Stop</button>
            </div>
          </div>
        </section>
      </div>

      <section class="card console">
        <div class="card-head">
          <div><h2>Console</h2></div>
          <div class="row">
            <div class="segmented" id="logFilter">
              ${["all", "info", "success", "warn", "error"].map((f) => html`
                <button data-f="${f}" class="${f === logFilter ? "active" : ""}">
                  ${f[0].toUpperCase() + f.slice(1)}${f === "error" ? raw(' <span data-k="errCount"></span>') : ""}
                </button>`)}
            </div>
            <a class="btn btn-ghost btn-sm" href="${api.logDownloadUrl}" title="Download full log">${icons.download}</a>
          </div>
        </div>
        <div class="console-body" id="logs"></div>
        <div class="console-foot">
          <span data-k="logCount">0 lines</span>
          <label class="check"><input type="checkbox" id="autoscroll" checked /> Auto-scroll</label>
        </div>
      </section>
    </div>
  `;

  const k = (name) => $(`[data-k="${name}"]`, view);
  const logsBox = $("#logs", view);
  let renderedLogs = 0;
  let lastLogs = [];

  // ---- actions

  const readSettings = () => {
    const workers = Math.min(20, Math.max(1, parseInt($("#workers", view).value, 10) || 6));
    const limitRaw = $("#limit", view).value.trim();
    const skip_existing = $("#skipExisting", view).checked;
    prefs.set("jobSettings", { workers, skip_existing });
    return { workers, skip_existing, limit: limitRaw ? parseInt(limitRaw, 10) : null };
  };

  const start = async (options) => {
    try {
      await api.start({ ...readSettings(), ...options });
      toast("Task started", "ok");
      store.refreshStatus();
    } catch (e) {
      toast(e.message, "err");
    }
  };

  $("#singleForm", view).addEventListener("submit", (e) => {
    e.preventDefault();
    start({ mode: "single_series", series_url: $("#singleUrl", view).value.trim() });
  });

  $$("[data-mode]", view).forEach((btn) =>
    btn.addEventListener("click", () => start({ mode: btn.dataset.mode })));

  $$("[data-ctrl]", view).forEach((btn) =>
    btn.addEventListener("click", async () => {
      try { await api[btn.dataset.ctrl](); store.refreshStatus(); } catch (e) { toast(e.message, "err"); }
    }));

  $("#dedupeBtn", view).addEventListener("click", async () => {
    const ok = await confirmDialog(
      "Merge duplicate folders?",
      "Seasons saved in more than one folder are merged into one folder per show. Extra copies are moved to data/_duplicates/, nothing is deleted.",
      "Merge",
    );
    if (ok) start({ mode: "dedupe" });
  });

  $("#resetBtn", view).addEventListener("click", async () => {
    const ok = await confirmDialog("Reset checkpoint?", "The next run will re-check every series from the start.", "Reset");
    if (!ok) return;
    try { await api.resetState(); toast("Checkpoint cleared", "ok"); } catch (e) { toast(e.message, "err"); }
  });

  $("#logFilter", view).addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    logFilter = btn.dataset.f;
    $$("#logFilter button", view).forEach((b) => b.classList.toggle("active", b === btn));
    renderedLogs = 0;
    logsBox.innerHTML = "";
    renderLogs(lastLogs);
  });

  // ---- rendering

  function renderLogs(logs) {
    // The server sends its latest ≤400 lines and resets them on each new task.
    // Append only what is new after the last line we drew; otherwise redraw.
    const last = lastLogs[lastLogs.length - 1];
    let from = 0;
    if (last && renderedLogs) {
      const idx = logs.findLastIndex((l) => l.time === last.time && l.message === last.message);
      if (idx >= 0) from = idx + 1;
      else logsBox.innerHTML = "";
    }
    lastLogs = logs;

    const fresh = logs.slice(from).filter((l) => logFilter === "all" || l.level === logFilter);
    renderedLogs = logs.length;

    if (fresh.length) {
      $(".console-empty", logsBox)?.remove();
      logsBox.insertAdjacentHTML("beforeend", fresh.map((l) =>
        `<div class="log log-${esc(l.level)}"><time>${esc(l.time)}</time><span dir="auto">${esc(l.message)}</span></div>`).join(""));
      if ($("#autoscroll", view).checked) logsBox.scrollTop = logsBox.scrollHeight;
    } else if (!logsBox.children.length) {
      logsBox.innerHTML = `<div class="console-empty">${logs.length ? "No lines match this filter." : "Logs appear here when a task runs."}</div>`;
    }

    k("errCount").textContent = logs.filter((l) => l.level === "error").length || "";
    k("logCount").textContent = `${logs.length} line${logs.length === 1 ? "" : "s"}`;
  }

  function renderStatus(s) {
    const busy = ["running", "paused", "stopping"].includes(s.state);
    const percent = s.percent ?? 0;

    k("percent").textContent = `${percent}%`;
    k("percent2").textContent = `${percent}%`;
    k("bar").style.width = `${percent}%`;
    k("stage").textContent = s.stage || "Waiting to start";
    const num = (n) => (n ?? 0).toLocaleString("en-US");
    k("count").textContent = `${num(s.current)} / ${num(s.total)}`;
    k("workers").textContent = `${s.workers ?? 6} threads` + (busy && s.rate_per_min ? ` · ${num(Math.round(s.rate_per_min))}/min` : "");
    k("ok").textContent = num(s.succeeded);
    k("fail").textContent = num(s.failed);
    k("elapsed").textContent = `Elapsed ${formatElapsed(s.elapsed_seconds)}` + (busy && s.eta_seconds != null ? ` · ~${formatElapsed(s.eta_seconds)} left` : "");
    k("mode").textContent = s.state === "offline" ? "Server unreachable" : busy ? (s.stage || "Working…") : "No active task";

    $$("[data-busy]", view).forEach((b) => (b.disabled = busy || s.state === "offline"));
    $('[data-ctrl="pause"]', view).disabled = s.state !== "running";
    $('[data-ctrl="resume"]', view).disabled = s.state !== "paused";
    $('[data-ctrl="stop"]', view).disabled = !(s.state === "running" || s.state === "paused");

    if (s.logs) renderLogs(s.logs);
  }

  if (store.status) renderStatus(store.status);
  else renderLogs([]);
  return store.on("status", renderStatus);
}
