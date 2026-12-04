// Thin wrapper over the dashboard's JSON API. Every call throws on a non-OK reply.

async function request(path, { method = "GET", body } = {}) {
  const res = await fetch(path, {
    method,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  let data = {};
  try { data = await res.json(); } catch {}
  if (!res.ok || data.ok === false) throw new Error(data.error || data.message || `Request failed (${res.status})`);
  return data;
}

const post = (path, body) => request(path, { method: "POST", body: body ?? {} });

export const api = {
  status: () => request("/api/status"),
  series: () => request("/api/series").then((d) => d.series || []),
  seriesDetail: (name) => request(`/api/series-detail?name=${encodeURIComponent(name)}`),

  start: (options) => post("/api/start", options),
  pause: () => post("/api/pause"),
  resume: () => post("/api/resume"),
  stop: () => post("/api/stop"),
  resetState: () => post("/api/reset-state"),
  retryEpisode: (series, season, episode_url) => post("/api/retry-episode", { series, season, episode_url }),

  logDownloadUrl: "/api/logs/download",
};
