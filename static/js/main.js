// Entry point: hash router, sidebar state, theme toggle.

import { store, startPolling } from "./store.js";
import { $, $$ } from "./ui.js";
import * as dashboard from "./pages/dashboard.js";
import * as library from "./pages/library.js";
import * as series from "./pages/series.js";

const ROUTES = [
  { pattern: /^\/dashboard$/, page: dashboard, nav: "dashboard" },
  { pattern: /^\/library$/, page: library, nav: "library" },
  { pattern: /^\/series\/(.+)$/, page: series, nav: "library" },
];

const STATE_LABELS = { idle: "Idle", running: "Running", paused: "Paused", stopping: "Stopping…", offline: "Offline" };

let cleanup = null;

function route() {
  const path = location.hash.slice(1) || "/dashboard";
  const match = ROUTES.map((r) => ({ r, m: path.match(r.pattern) })).find((x) => x.m);
  if (!match) {
    location.replace("#/dashboard");
    return;
  }

  cleanup?.();
  const view = $("#view");
  view.innerHTML = "";
  window.scrollTo(0, 0);

  $$(".nav a").forEach((a) => a.classList.toggle("active", a.dataset.nav === match.r.nav));
  const params = match.m.slice(1).map(decodeURIComponent);
  cleanup = match.r.page.render(view, ...params) || null;
}

function bindSidebar() {
  store.on("status", (s) => {
    $("#jobPill").dataset.state = s.state;
    $("#jobPillText").textContent = STATE_LABELS[s.state] || s.state;
  });
  store.on("library", (list) => {
    $("#navLibCount").textContent = list.length;
  });
}

function bindTheme() {
  const root = document.documentElement;
  $("#themeToggle").addEventListener("click", () => {
    const isDark = root.dataset.theme
      ? root.dataset.theme === "dark"
      : matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = isDark ? "light" : "dark";
    try { localStorage.setItem("theme", root.dataset.theme); } catch {}
  });
}

if (location.protocol !== "file:") {
  bindSidebar();
  bindTheme();
  window.addEventListener("hashchange", route);
  route();
  startPolling();
}
