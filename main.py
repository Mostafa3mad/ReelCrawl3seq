"""ReelCrawl3seq — start here.

Dashboard (default):
    python main.py                      open the web dashboard
    python main.py --port 9000 --no-browser

Terminal only (same steps as the dashboard buttons):
    python main.py sitemap              1. list every series      → data/sitemap.json
    python main.py episodes             2. seasons + episodes      → data/series_download/
    python main.py servers              3. watch-server links      → into each info.json
    python main.py full                 1 → 2 → 3
    python main.py series <URL>         one series by its URL (download + servers)
    python main.py retry <FOLDER>       re-extract missing servers of one downloaded series
    python main.py dedupe               merge duplicate series folders into one folder per show

Common options: --workers N  --limit N  --no-skip (redo items already done)
"""

import argparse
import sys
import webbrowser

from extractor import JobManager
from extractor.config import DEFAULT_WORKERS

# CLI command → (JobManager mode, needs a target argument)
COMMANDS = {
    "sitemap": ("sitemap", False),
    "episodes": ("episodes", False),
    "servers": ("servers", False),
    "full": ("full", False),
    "series": ("single_series", True),
    "retry": ("retry_series", True),
    "dedupe": ("dedupe", False),
}


def run_dashboard(host: str, port: int, open_browser: bool) -> None:
    from web import serve  # imported here so terminal commands don't load the server

    manager = JobManager()
    server = serve(manager, host, port)
    url = f"http://{host}:{port}/"
    print(f"Dashboard running at {url}  (Ctrl+C to stop)")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        manager.stop()
        server.server_close()


def run_command(name: str, target: str | None, workers: int, limit: int | None, skip: bool) -> int:
    mode, _ = COMMANDS[name]
    manager = JobManager(echo=True)
    ok, msg = manager.start(mode, workers=workers, skip_existing=skip, limit=limit, series_url=target)
    if not ok:
        print(msg, file=sys.stderr)
        return 1
    try:
        manager.wait()
    except KeyboardInterrupt:
        manager.stop()
        manager.wait()
    status = manager.get_status()
    print(f"\nDone: {status['succeeded']} succeeded, {status['failed']} failed.")
    return 0 if status["failed"] == 0 else 2


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?", choices=COMMANDS, help="run a step in the terminal instead of the dashboard")
    parser.add_argument("target", nargs="?", help="series URL (for 'series') or folder name (for 'retry')")
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS, help=f"parallel requests (default {DEFAULT_WORKERS})")
    parser.add_argument("--limit", type=int, help="only process the first N items")
    parser.add_argument("--no-skip", action="store_true", help="redo items that are already done")
    parser.add_argument("--host", default="127.0.0.1", help="dashboard host")
    parser.add_argument("--port", type=int, default=8766, help="dashboard port")
    parser.add_argument("--no-browser", action="store_true", help="don't open the browser")
    args = parser.parse_args()

    if not args.command:
        run_dashboard(args.host, args.port, not args.no_browser)
        return 0

    if COMMANDS[args.command][1] and not args.target:
        parser.error(f"'{args.command}' needs a target")
    return run_command(args.command, args.target, args.workers, args.limit, not args.no_skip)


if __name__ == "__main__":
    sys.exit(main())
