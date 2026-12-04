// Small UI helpers shared by every page: escaping, toasts, confirm dialog, icons.

const ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
export const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ESC[c]);

/** Markup that is already safe; html`` inserts it as-is. */
class SafeHtml {
  constructor(value) { this.value = String(value); }
  toString() { return this.value; }
}
export const raw = (value) => new SafeHtml(value);

/** Tagged template that escapes interpolations. Nested html`` and arrays of it stay intact. */
export function html(strings, ...values) {
  const part = (v) => (v instanceof SafeHtml ? v.value : Array.isArray(v) ? v.map(part).join("") : esc(v));
  return raw(strings.reduce((out, str, i) => out + part(values[i - 1]) + str));
}

export const $ = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

export function toast(message, kind = "info", ms = 3200) {
  const el = document.createElement("div");
  el.className = `toast ${kind}`;
  el.textContent = message;
  $("#toasts").append(el);
  setTimeout(() => {
    el.classList.add("out");
    setTimeout(() => el.remove(), 220);
  }, ms);
}

export function confirmDialog(title, text, okLabel = "Confirm") {
  const dlg = $("#confirmDialog");
  $("#confirmTitle", dlg).textContent = title;
  $("#confirmText", dlg).textContent = text;
  $("#confirmOk", dlg).textContent = okLabel;
  dlg.returnValue = "";
  dlg.showModal();
  return new Promise((resolve) => {
    dlg.addEventListener("close", () => resolve(dlg.returnValue === "ok"), { once: true });
  });
}

export async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    toast("Copied to clipboard", "ok", 1600);
  } catch {
    toast("Could not copy", "err");
  }
}

export function formatElapsed(seconds) {
  const s = Math.floor(seconds || 0);
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), r = s % 60;
  if (h) return `${h}h ${m}m`;
  if (m) return `${m}m ${r}s`;
  return `${r}s`;
}

export const coverUrl = (rel) => (rel ? `/covers/${rel.split("/").map(encodeURIComponent).join("/")}` : "");

export const pct = (part, total) => (total > 0 ? Math.round((part / total) * 100) : 0);

/** Read/write a small preference without letting storage errors break the page. */
export const prefs = {
  get(key, fallback) {
    try { const v = localStorage.getItem(key); return v === null ? fallback : JSON.parse(v); } catch { return fallback; }
  },
  set(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch {}
  },
};

const path = (d) => raw(`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`);
export const icons = {
  play: path("M8 5v14l11-7z"),
  pause: path("M6 19h4V5H6zm8-14v14h4V5z"),
  stop: path("M6 6h12v12H6z"),
  refresh: path("M17.65 6.35A7.95 7.95 0 0 0 12 4a8 8 0 1 0 7.75 10h-2.08A6 6 0 1 1 12 6c1.66 0 3.14.69 4.22 1.78L13 11h7V4z"),
  download: path("M5 20h14v-2H5zM19 9h-4V3H9v6H5l7 7z"),
  search: path("M15.5 14h-.79l-.28-.27A6.47 6.47 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14"),
  back: path("M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20z"),
  copy: path("M16 1H4a2 2 0 0 0-2 2v14h2V3h12zm3 4H8a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2m0 16H8V7h11z"),
  external: path("M19 19H5V5h7V3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14c1.1 0 2-.9 2-2v-7h-2zM14 3v2h3.59l-9.83 9.83 1.41 1.41L19 6.41V10h2V3z"),
  clock: path("M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20m0 18a8 8 0 1 1 0-16 8 8 0 0 1 0 16m.5-13H11v6l5.25 3.15.75-1.23-4.5-2.67z"),
  film: path("M18 4l2 4h-3l-2-4h-2l2 4h-3l-2-4H8l2 4H7L5 4H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V4z"),
  server: path("M20 13H4a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h16a1 1 0 0 0 1-1v-6a1 1 0 0 0-1-1M7 19a2 2 0 1 1 0-4 2 2 0 0 1 0 4M20 3H4a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h16a1 1 0 0 0 1-1V4a1 1 0 0 0-1-1M7 9a2 2 0 1 1 0-4 2 2 0 0 1 0 4"),
  trash: path("M6 19a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V7H6zM19 4h-3.5l-1-1h-5l-1 1H5v2h14z"),
  bolt: path("M7 2v11h3v9l7-12h-4l4-8z"),
};
