// App-wide state: the running job's status (polled) and the downloaded library.
// Pages subscribe to changes instead of polling on their own.

import { api } from "./api.js";

const listeners = { status: new Set(), library: new Set() };
const emit = (kind, value) => listeners[kind].forEach((fn) => fn(value));

export const store = {
  status: null,
  library: [],
  libraryLoaded: false,

  on(kind, fn) {
    listeners[kind].add(fn);
    return () => listeners[kind].delete(fn);
  },

  async refreshLibrary() {
    try {
      this.library = await api.series();
      this.libraryLoaded = true;
      emit("library", this.library);
    } catch { /* server briefly unavailable; next refresh will retry */ }
  },

  async refreshStatus() {
    try {
      const prev = this.status;
      this.status = await api.status();
      emit("status", this.status);

      const wasBusy = prev && prev.state !== "idle";
      if (wasBusy && this.status.state === "idle") this.refreshLibrary();
    } catch {
      if (this.status?.state !== "offline") {
        this.status = { ...(this.status || {}), state: "offline" };
        emit("status", this.status);
      }
    }
  },
};

let ticks = 0;
export function startPolling() {
  store.refreshStatus();
  store.refreshLibrary();
  setInterval(() => {
    store.refreshStatus();
    // While a job runs, pick up newly written series every 10s.
    if (store.status?.state === "running" && ++ticks % 10 === 0) store.refreshLibrary();
  }, 1000);
}
