"""The extraction steps.

    1. run_sitemap   – list every series on the site       → data/sitemap.json
    2. run_episodes  – each series' seasons and episodes    → data/series_download/…/info.json + cover.jpg
    3. run_servers   – each episode's watch-server links    → written into those info.json files

Plus helpers the dashboard uses: one series by URL, re-try a series, re-try one episode.

Every run_* function receives the JobManager as `job` and uses it to report
progress (job.begin_stage / job.tick), log (job.log) and honour pause/stop
(job.proceed). They all accept the same keyword options so jobs.py can call
any of them the same way.
"""

from __future__ import annotations

import concurrent.futures
import os
import threading
from typing import TYPE_CHECKING, Callable

from . import site, storage
from .config import SERIES_LIST_URL
from .http_client import fetch_bytes, fetch_html
from .parsers import detect_total_pages, parse_series_page, watch_url_for

if TYPE_CHECKING:
    from .jobs import JobManager


# ================================================================ 1. sitemap


def run_sitemap(job: JobManager, workers: int, limit: int | None = None, **_: object) -> bool:
    job.begin_stage("1/3 Fetching sitemap", total=1)
    job.log(f"Reading first page of {SERIES_LIST_URL}…")

    first_html = fetch_html(SERIES_LIST_URL)
    detected = detect_total_pages(first_html)
    last_page = min(limit, detected) if limit else detected
    job.set_total(last_page)
    job.tick()
    job.log(f"Found {detected} pages (fetching {last_page}).")

    pages: dict[int, list[dict[str, object]]] = {1: parse_series_page(first_html, 1)}

    def fetch(page: int) -> list[dict[str, object]]:
        return site.fetch_series_list_page(page) if job.proceed() else []

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(fetch, p): p for p in range(2, last_page + 1)}
        for fut in concurrent.futures.as_completed(futures):
            if job.stopped:
                break
            page = futures[fut]
            try:
                items = fut.result()
                if items:
                    pages[page] = items
                job.tick()
            except Exception as exc:
                job.tick(ok=False)
                job.log(f"Page {page} failed: {exc}", "error")

    # Flatten in page order, dropping duplicates.
    seen: set[str] = set()
    all_items = []
    for page in sorted(pages):
        for item in pages[page]:
            if item["url"] not in seen:
                seen.add(str(item["url"]))
                all_items.append(item)

    storage.write_json(job.paths.sitemap, all_items)
    job.log(f"Saved {len(all_items)} series to sitemap.json", "success")
    return not job.stopped


# ================================================================ 2. series & episodes


class SeasonRegistry:
    """Makes sure each season is downloaded once per run, into one folder per show.

    The site lists the same show under several pages (one per season, dubbed,
    subbed, sometimes two spellings), and every one of those pages carries the
    tabs of *all* the show's seasons. Seasons are therefore keyed by season_id:
    a season already claimed in this run is skipped, and a season already on
    disk is updated in place.
    """

    def __init__(self, series_root: str) -> None:
        self.lock = threading.Lock()
        self.on_disk = storage.season_index(series_root)  # season_id → season folder
        self.claimed: set[str] = set()

    def claim(self, seasons: list[dict[str, object]]) -> list[dict[str, object]]:
        """Return the seasons nobody has taken yet in this run, and take them."""
        with self.lock:
            free = [s for s in seasons if s.get("id") is None or str(s["id"]) not in self.claimed]
            self.claimed.update(str(s["id"]) for s in free if s.get("id") is not None)
            return free

    def folder_of(self, season_id: object) -> str | None:
        with self.lock:
            return self.on_disk.get(str(season_id)) if season_id is not None else None

    def remember(self, season_id: object, folder: str) -> None:
        if season_id is not None:
            with self.lock:
                self.on_disk.setdefault(str(season_id), folder)


def download_series(job: JobManager, item: dict[str, object], skip_existing: bool, registry: SeasonRegistry) -> list[str]:
    """Fetch one series: every season's episode list, cover and details. Returns the info.json paths."""
    page = site.SeriesPage(str(item["url"]))
    series_title = str(page.details["title"] or item.get("title") or "series")
    all_seasons = page.seasons()
    seasons = registry.claim(all_seasons)
    if not seasons:
        job.log(f"Skipped duplicate page (its seasons are already fetched): {series_title}")
        return []

    # One folder per show: reuse the folder of a season we already have, else the show's main name.
    known = next((registry.folder_of(s.get("id")) for s in all_seasons if registry.folder_of(s.get("id"))), None)
    series_dir = os.path.dirname(known) if known else os.path.join(
        job.paths.series_root, storage.sanitize_name(storage.main_series_name(series_title))
    )
    base_name = os.path.basename(series_dir)
    os.makedirs(series_dir, exist_ok=True)

    main_cover_url = page.details["poster_url"] or item.get("image")
    main_cover_bytes: bytes | None = None
    info_paths: list[str] = []

    for season in seasons:
        if not job.proceed():
            break

        episodes = page.season_episodes(season)

        # Non-active seasons have their own series page with their own poster/story.
        season_url, details = page.url, page.details
        if not season.get("active") and season.get("id"):
            season_url = page.season_url(episodes)
            if season_url != page.url:
                try:
                    details = site.fetch_series_details(season_url)
                except Exception:
                    pass

        season_dir = registry.folder_of(season.get("id")) or os.path.join(
            series_dir, storage.season_folder_name(series_dir, base_name, str(season["name"]), season.get("id"))
        )
        os.makedirs(season_dir, exist_ok=True)
        registry.remember(season.get("id"), season_dir)

        # Cover: reuse the main poster's bytes when the season shares it.
        cover_url = details["poster_url"] or main_cover_url
        cover_path = os.path.join(season_dir, "cover.jpg")
        if cover_url and not (skip_existing and os.path.exists(cover_path)):
            data = main_cover_bytes if cover_url == main_cover_url else None
            if data is None:
                try:
                    data = fetch_bytes(str(cover_url), headers={"Referer": season_url})
                    if cover_url == main_cover_url:
                        main_cover_bytes = data
                except Exception:
                    pass
            if data is not None:
                with open(cover_path, "wb") as f:
                    f.write(data)

        info_path = os.path.join(season_dir, "info.json")
        if skip_existing:
            episodes = storage.merge_episodes(episodes, info_path)

        storage.write_json(info_path, {
            "series_title": str(details["title"] or series_title),
            "series_url": season_url,
            "season_name": season["name"],
            "season_id": season["id"],
            "cover_url": cover_url,
            "story": details["story"],
            "metadata": details["meta"],
            "episodes_count": len(episodes),
            "episodes": episodes,
        })
        info_paths.append(info_path)

    return info_paths


def run_episodes(job: JobManager, workers: int, skip_existing: bool = True, limit: int | None = None, **_: object) -> bool:
    series_list = storage.read_json(job.paths.sitemap)
    if not isinstance(series_list, list):
        raise FileNotFoundError("sitemap.json not found. Run step 1 (Fetch sitemap) first.")

    subset = series_list[:limit] if limit else series_list
    pending = [s for s in subset if str(s.get("url")) not in job.completed_series] if skip_existing else subset
    if len(pending) < len(subset):
        job.log(f"Resuming: skipped {len(subset) - len(pending)} already-completed series.")

    job.begin_stage("2/3 Fetching series & episodes", total=len(pending))
    job.log(f"Fetching {len(pending)} series…")
    if not pending:
        job.log("All series in range are already completed.", "success")
        return True

    registry = SeasonRegistry(job.paths.series_root)

    def task(item: dict[str, object]) -> bool:
        if not job.proceed():
            return False
        download_series(job, item, skip_existing, registry)
        return True

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(task, item): item for item in pending}
        since_save = 0
        for fut in concurrent.futures.as_completed(futures):
            if job.stopped:
                break
            item = futures[fut]
            try:
                if fut.result():
                    job.mark_series_done(str(item["url"]))
                    job.tick()
                    job.log(f"Fetched: {item.get('title') or item['url']}")
                    since_save += 1
                    if since_save >= 5:  # checkpoint every few series
                        job.save_checkpoint()
                        since_save = 0
            except Exception as exc:
                job.tick(ok=False)
                job.log(f"Failed {item.get('url')}: {exc}", "error")

    job.save_checkpoint()
    return not job.stopped


# ================================================================ 3. servers


EpisodeCallback = Callable[[dict[str, object], Exception | None], None]
SAVE_EVERY = 10  # write a season's info.json after this many new episodes


class _Season:
    """One info.json being filled in: its data, and how many of its episodes are still pending."""

    def __init__(self, path: str, data: dict[str, object], pending: int, label: str) -> None:
        self.path = path
        self.data = data
        self.pending = pending
        self.label = label
        self.unsaved = 0

    def save(self) -> None:
        storage.write_json(self.path, self.data)
        self.unsaved = 0


def extract_servers(
    job: JobManager,
    info_files: list[str],
    workers: int,
    skip_existing: bool,
    stage: str,
    on_episode: EpisodeCallback | None = None,
) -> None:
    """Fill in watch servers for every pending episode of these info.json files.

    All episodes share one thread pool, so threads never sit idle waiting for the
    last episode of a season. Progress is counted per episode. Each season is
    saved every SAVE_EVERY episodes and when its last episode finishes.
    """
    queue: list[tuple[_Season, dict[str, object]]] = []
    skipped_seasons = 0
    for path in info_files:
        data = storage.read_json(path)
        if not isinstance(data, dict):
            job.log(f"Skipped unreadable file: {path}", "error")
            continue
        todo = [
            ep for ep in data.get("episodes", [])
            if not (skip_existing and storage.is_episode_complete(ep)) and (ep.get("watch_url") or ep.get("url"))
        ]
        if not todo:
            skipped_seasons += 1
            continue
        season = _Season(path, data, len(todo), os.path.relpath(path, job.paths.series_root))
        queue.extend((season, ep) for ep in todo)

    if skipped_seasons:
        job.log(f"Resuming: skipped {skipped_seasons} already-extracted seasons.")
    job.begin_stage(stage, total=len(queue))
    job.log(f"Extracting servers for {len(queue):,} episodes in {len(info_files) - skipped_seasons:,} seasons…")

    def task(ep: dict[str, object]) -> dict[str, object] | None:
        if not job.proceed():
            return None
        return site.extract_episode(str(ep.get("watch_url") or watch_url_for(str(ep["url"]))))

    touched: set[_Season] = set()
    jobs_iter = iter(queue)
    in_flight: dict[concurrent.futures.Future, tuple[_Season, dict[str, object]]] = {}

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:

        def refill() -> None:
            # Keep a small window queued instead of submitting 100K futures up front.
            while len(in_flight) < workers * 2 and not job.stopped:
                item = next(jobs_iter, None)
                if item is None:
                    return
                in_flight[pool.submit(task, item[1])] = item

        refill()
        while in_flight:
            done, _ = concurrent.futures.wait(in_flight, return_when=concurrent.futures.FIRST_COMPLETED)
            for fut in done:
                season, ep = in_flight.pop(fut)
                try:
                    found = fut.result()
                except Exception as exc:
                    job.tick(ok=False)
                    if on_episode:
                        on_episode(ep, exc)
                    else:
                        job.log(f"Episode failed ({ep.get('url')}): {exc}", "error")
                else:
                    if found is None:  # stopped before it ran
                        continue
                    storage.apply_episode_data(ep, found)
                    season.unsaved += 1
                    touched.add(season)
                    job.tick()
                    if on_episode:
                        on_episode(ep, None)
                season.pending -= 1
                if season.pending == 0:
                    season.save()
                    touched.discard(season)
                    job.log(f"Updated servers: {season.label}", "success")
                elif season.unsaved >= SAVE_EVERY:
                    season.save()
            refill()

    for season in touched:  # stopped mid-season: keep what we have
        if season.unsaved:
            season.save()


def run_servers(job: JobManager, workers: int, skip_existing: bool = True, limit: int | None = None, **_: object) -> bool:
    info_files = storage.find_info_files(job.paths.series_root)
    if limit:
        info_files = info_files[:limit]
    extract_servers(job, info_files, workers, skip_existing, "3/3 Extracting servers")
    return not job.stopped


# ================================================================ combined / targeted runs


def run_full(job: JobManager, **options: object) -> None:
    """Steps 1 → 2 → 3, stopping early if a step is stopped."""
    if run_sitemap(job, **options) and run_episodes(job, **options):
        run_servers(job, **options)


def run_single_series(job: JobManager, workers: int, skip_existing: bool = True, target: str | None = None, **_: object) -> None:
    """Download one series by its URL, then extract all its servers (one progress tick per episode)."""
    if not target:
        raise ValueError("Please provide a series URL.")
    url = target.strip()

    job.begin_stage("Single series: fetching seasons", total=1)
    job.log(f"Fetching series: {url}")
    info_paths = download_series(job, {"url": url}, skip_existing, SeasonRegistry(job.paths.series_root))
    job.log(f"Saved {len(info_paths)} season(s).")

    def on_episode(ep: dict[str, object], error: Exception | None) -> None:
        if error:
            job.log(f"Episode failed: {error}", "error")
        else:
            job.log(f"Extracted: {ep.get('title')} ({len(ep.get('servers') or {})} servers)", "success")

    extract_servers(job, info_paths, workers, skip_existing, "Single series: extracting servers", on_episode)


def run_retry_series(job: JobManager, workers: int, skip_existing: bool = True, target: str | None = None, **_: object) -> None:
    """Re-extract missing servers for one downloaded series (target = its folder name)."""
    series_dir = storage.safe_join(job.paths.series_root, target or "")
    if not series_dir or not os.path.isdir(series_dir):
        raise FileNotFoundError(f"Series folder not found: {target}")

    info_files = storage.series_info_files(series_dir)
    job.log(f"Re-extracting missing episodes for {target} ({len(info_files)} seasons)…")
    extract_servers(job, info_files, workers, skip_existing, f"Retrying missing: {target}")


def retry_single_episode(job: JobManager, series: str, season: str, episode_url: str) -> dict[str, object]:
    """Re-extract one episode right away (not as a background job)."""
    info_path = storage.safe_join(job.paths.series_root, series, season, "info.json")
    if not info_path or not os.path.isfile(info_path):
        raise FileNotFoundError("Season info.json not found.")

    data = storage.read_json(info_path)
    episodes = data.get("episodes", []) if isinstance(data, dict) else []
    ep = next((e for e in episodes if str(e.get("url")) == episode_url), None)
    if ep is None:
        raise ValueError("Episode not found in info.json.")

    found = site.extract_episode(str(ep.get("watch_url") or watch_url_for(str(ep["url"]))))
    storage.apply_episode_data(ep, found, keep_old_servers=False)
    storage.write_json(info_path, data)

    job.log(f"Retried episode: {ep.get('title')} ({len(ep['servers'])} servers)", "success")
    return ep
