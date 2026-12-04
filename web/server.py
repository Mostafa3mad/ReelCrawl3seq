"""HTTP server for the dashboard.

    /                 → static/index.html (the single-page app)
    /static/…         → files in static/
    /covers/…         → cover images from data/series_download/
    /api/…            → JSON API, see ROUTES below
"""

import json
import mimetypes
import os
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable

from extractor import JobManager, storage
from extractor.config import STATIC_DIR

# Windows' registry can map .js/.css to the wrong types; pin them.
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")

Query = dict[str, list[str]]
Body = dict[str, object]
Handler = Callable[[JobManager, Query, Body], object]


class ApiError(Exception):
    def __init__(self, message: str, status: int = HTTPStatus.BAD_REQUEST) -> None:
        super().__init__(message)
        self.status = status


# ================================================================ API handlers
# Each takes (manager, query, body) and returns something JSON-serialisable.


def api_status(m: JobManager, q: Query, b: Body) -> object:
    return m.get_status()


def api_series(m: JobManager, q: Query, b: Body) -> object:
    return {"series": storage.scan_downloaded_series(m.paths.series_root)}


def api_series_detail(m: JobManager, q: Query, b: Body) -> object:
    name = (q.get("name") or [""])[0].strip()
    detail = storage.load_series_detail(m.paths.series_root, name)
    if detail is None:
        raise ApiError("Series not found", HTTPStatus.NOT_FOUND)
    return detail


def api_start(m: JobManager, q: Query, b: Body) -> object:
    limit = b.get("limit")
    ok, msg = m.start(
        mode=str(b.get("mode") or ""),
        workers=int(b.get("workers") or 6),
        skip_existing=bool(b.get("skip_existing", True)),
        limit=int(limit) if limit not in (None, "") else None,
        series_url=str(b["series_url"]) if b.get("series_url") else None,
    )
    if not ok:
        raise ApiError(msg, HTTPStatus.CONFLICT)
    return {"ok": True, "message": msg}


def api_retry_episode(m: JobManager, q: Query, b: Body) -> object:
    ep = m.retry_single_episode(str(b.get("series") or ""), str(b.get("season") or ""), str(b.get("episode_url") or ""))
    return {"ok": True, "episode": ep}


def _action(method: str) -> Handler:
    def handler(m: JobManager, q: Query, b: Body) -> object:
        getattr(m, method)()
        return {"ok": True}
    return handler


ROUTES: dict[tuple[str, str], Handler] = {
    ("GET", "/api/status"): api_status,
    ("GET", "/api/series"): api_series,
    ("GET", "/api/series-detail"): api_series_detail,
    ("POST", "/api/start"): api_start,
    ("POST", "/api/pause"): _action("pause"),
    ("POST", "/api/resume"): _action("resume"),
    ("POST", "/api/stop"): _action("stop"),
    ("POST", "/api/reset-state"): _action("reset_state"),
    ("POST", "/api/retry-episode"): api_retry_episode,
}


# ================================================================ HTTP plumbing


def make_handler(manager: JobManager) -> type[BaseHTTPRequestHandler]:
    class DashboardHandler(BaseHTTPRequestHandler):
        server_version = "ReelCrawl3seq/2.0"

        def log_message(self, format: str, *args: object) -> None:  # keep the terminal quiet
            return

        def do_GET(self) -> None:
            self._dispatch("GET")

        def do_POST(self) -> None:
            self._dispatch("POST")

        # ---- routing

        def _dispatch(self, method: str) -> None:
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path

            handler = ROUTES.get((method, path))
            if handler:
                try:
                    body = self._read_body() if method == "POST" else {}
                    self._send_json(handler(manager, urllib.parse.parse_qs(parsed.query), body))
                except ApiError as exc:
                    self._send_json({"ok": False, "error": str(exc)}, exc.status)
                except Exception as exc:  # a handler bug must not kill the server
                    self._send_json({"ok": False, "error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)
                return

            if method == "GET" and path == "/api/logs/download":
                self._send_file(manager.paths.log, download_name="scraper.log")
            elif method != "GET" or path.startswith("/api/"):
                self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
            elif path.startswith("/covers/"):
                self._send_file(storage.safe_join(manager.paths.series_root, urllib.parse.unquote(path[8:])))
            elif path.startswith("/static/"):
                self._send_file(storage.safe_join(STATIC_DIR, urllib.parse.unquote(path[8:])))
            else:
                self._send_file(os.path.join(STATIC_DIR, "index.html"))  # SPA shell

        # ---- request / response helpers

        def _read_body(self) -> Body:
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length).decode("utf-8", errors="replace").strip() if length > 0 else ""
            if not raw:
                return {}
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ApiError("Request body must be a JSON object")
            return data

        def _send(self, status: int, body: bytes, content_type: str, extra: dict[str, str] | None = None) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-cache")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _send_json(self, payload: object, status: int = HTTPStatus.OK) -> None:
            self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def _send_file(self, path: str | None, download_name: str | None = None) -> None:
            if not path or not os.path.isfile(path):
                self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
                return
            ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
            if ctype.startswith("text/") or ctype == "application/json":
                ctype += "; charset=utf-8"
            with open(path, "rb") as f:
                body = f.read()
            extra = {"Content-Disposition": f'attachment; filename="{download_name}"'} if download_name else None
            self._send(HTTPStatus.OK, body, ctype, extra)

    return DashboardHandler


def serve(manager: JobManager, host: str, port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(manager))
