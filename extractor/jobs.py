"""The background job runner: one task at a time, with progress, logs, pause and stop.

This file only manages *state*. The actual work of each step lives in
pipeline.py, which calls back into the JobManager to report progress.
"""

import threading
import time
from datetime import datetime

from . import dedupe, pipeline, storage
from .config import DEFAULT_WORKERS, MAX_LOG_LINES, MAX_WORKERS, DataPaths

# mode name → function in pipeline.py that runs it
MODES = {
    "sitemap": pipeline.run_sitemap,
    "episodes": pipeline.run_episodes,
    "servers": pipeline.run_servers,
    "full": pipeline.run_full,
    "single_series": pipeline.run_single_series,
    "retry_series": pipeline.run_retry_series,
    "dedupe": dedupe.run_dedupe,
}


class JobManager:
    def __init__(self, paths: DataPaths | None = None, echo: bool = False) -> None:
        self.paths = paths or DataPaths()
        self.echo = echo  # also print log lines to the terminal (CLI mode)

        self._lock = threading.Lock()
        self._unpaused = threading.Event()
        self._unpaused.set()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

        self.state = "idle"  # idle | running | paused | stopping
        self.mode = ""
        self.stage = ""
        self.current = 0
        self.total = 0
        self.succeeded = 0
        self.failed = 0
        self.workers = DEFAULT_WORKERS
        self.started_at: float | None = None
        self.stage_started_at: float | None = None
        self.finished_at: float | None = None
        self.logs: list[dict[str, str]] = []
        self.completed_series: set[str] = storage.load_completed_series(self.paths.state)

    # ------------------------------------------------------------ public API (used by the web server / CLI)

    def get_status(self) -> dict[str, object]:
        with self._lock:
            now = self.finished_at or time.time()
            elapsed = max(0.0, now - self.started_at) if self.started_at else 0.0
            # speed of the current stage, and time left at that speed
            stage_secs = max(0.0, now - self.stage_started_at) if self.stage_started_at else 0.0
            rate = self.current / stage_secs * 60 if stage_secs >= 5 and self.current else 0.0
            eta = (self.total - self.current) / rate * 60 if rate and self.state != "idle" else None
            return {
                "state": self.state,
                "mode": self.mode,
                "stage": self.stage,
                "current": self.current,
                "total": self.total,
                "percent": round(self.current / self.total * 100, 1) if self.total else 0.0,
                "succeeded": self.succeeded,
                "failed": self.failed,
                "workers": self.workers,
                "elapsed_seconds": round(elapsed, 1),
                "rate_per_min": round(rate, 1),
                "eta_seconds": round(eta) if eta is not None else None,
                "logs": list(self.logs),
            }

    def start(
        self,
        mode: str,
        workers: int = DEFAULT_WORKERS,
        skip_existing: bool = True,
        limit: int | None = None,
        series_url: str | None = None,
    ) -> tuple[bool, str]:
        if mode not in MODES:
            return False, f"Unknown mode: {mode}"
        with self._lock:
            if self.state != "idle":
                return False, "A task is already running."
            self.state = "running"
            self.mode = mode
            self.stage = "Preparing..."
            self.current = self.total = self.succeeded = self.failed = 0
            self.workers = max(1, min(MAX_WORKERS, workers))
            self.started_at = self.stage_started_at = time.time()
            self.finished_at = None
            self.logs = []
            self._stop.clear()
            self._unpaused.set()

        options = {"workers": self.workers, "skip_existing": skip_existing, "limit": limit, "target": series_url}
        self._thread = threading.Thread(target=self._run, args=(mode, options), daemon=True)
        self._thread.start()
        return True, "Task started."

    def wait(self) -> None:
        """Block until the current task ends (used by the CLI)."""
        if self._thread:
            self._thread.join()

    def pause(self) -> None:
        with self._lock:
            if self.state != "running":
                return
            self._unpaused.clear()
            self.state = "paused"
        self.log("Task paused.", "warn")

    def resume(self) -> None:
        with self._lock:
            if self.state != "paused":
                return
            self._unpaused.set()
            self.state = "running"
        self.log("Task resumed.", "info")

    def stop(self) -> None:
        with self._lock:
            if self.state not in ("running", "paused"):
                return
            self._stop.set()
            self._unpaused.set()
            self.state = "stopping"
        self.log("Stopping task...", "warn")

    def reset_state(self) -> None:
        with self._lock:
            self.completed_series.clear()
        storage.save_completed_series(self.paths.state, set())
        self.log("Resume state cleared. Next run will start fresh.", "warn")

    def retry_single_episode(self, series: str, season: str, episode_url: str) -> dict[str, object]:
        return pipeline.retry_single_episode(self, series, season, episode_url)

    # ------------------------------------------------------------ helpers for pipeline.py

    def log(self, message: str, level: str = "info") -> None:
        now = datetime.now()
        with self._lock:
            self.logs.append({"time": now.strftime("%H:%M:%S"), "level": level, "message": message})
            del self.logs[:-MAX_LOG_LINES]
            try:
                with open(self.paths.log, "a", encoding="utf-8") as f:
                    f.write(f"[{now:%Y-%m-%d %H:%M:%S}] [{level.upper()}] {message}\n")
            except OSError:
                pass
        if self.echo:
            print(f"[{now:%H:%M:%S}] {level.upper():7} {message}", flush=True)

    def begin_stage(self, label: str, total: int) -> None:
        with self._lock:
            self.stage = label
            self.stage_started_at = time.time()
            self.total = total
            self.current = self.succeeded = self.failed = 0

    def set_total(self, total: int) -> None:
        with self._lock:
            self.total = total

    def tick(self, ok: bool = True, count: int = 1) -> None:
        """Record `count` finished items."""
        with self._lock:
            self.current += count
            if ok:
                self.succeeded += count
            else:
                self.failed += count

    def proceed(self) -> bool:
        """Block while paused. Returns False once a stop was requested."""
        while not self._unpaused.is_set():
            if self._stop.is_set():
                return False
            time.sleep(0.2)
        return not self._stop.is_set()

    @property
    def stopped(self) -> bool:
        return self._stop.is_set()

    def mark_series_done(self, url: str) -> None:
        with self._lock:
            self.completed_series.add(url)

    def save_checkpoint(self) -> None:
        with self._lock:
            urls = set(self.completed_series)
        storage.save_completed_series(self.paths.state, urls)

    # ------------------------------------------------------------ runner

    def _run(self, mode: str, options: dict[str, object]) -> None:
        try:
            MODES[mode](self, **options)
        except Exception as exc:
            self.log(f"Error: {exc}", "error")
        finally:
            with self._lock:
                self.finished_at = time.time()
                self.state = "idle"
                self.stage = "Stopped" if self._stop.is_set() else "Completed"
            self.log("Task finished.", "success")
