"""Merge duplicate series folders that older runs created.

The site lists one show under several pages (one per season, dubbed, subbed,
sometimes two spellings), and each page carries the tabs of all the show's
seasons, so older runs saved the same season (same season_id) in several
folders. This step leaves exactly one folder per show:

    • folders that share a season_id, or have the same main name, become one group
    • the group gets the show's main name ('مسلسل أبي', not 'مسلسل أبي الموسم الاول')
    • each season keeps its most complete copy, with servers merged in from the others
    • the other copies are moved to data/_duplicates/ (nothing is deleted)
"""

from __future__ import annotations

import collections
import os
import shutil
import struct
from typing import TYPE_CHECKING

from . import storage

if TYPE_CHECKING:
    from .jobs import JobManager


def _image_pixels(path: str) -> int:
    """Width × height of a JPEG or PNG (the site serves both, all saved as cover.jpg). 0 if unknown."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return 0
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return w * h
    i = 2
    while data[:2] == b"\xff\xd8" and i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):  # start-of-frame
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w * h
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:  # markers with no length
            i += 2
            continue
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return 0


class _Copy:
    """One season folder on disk."""

    def __init__(self, path: str, data: dict[str, object]) -> None:
        self.path = path  # the season folder
        self.data = data
        self.series = os.path.basename(os.path.dirname(path))

    @property
    def episodes(self) -> list[dict[str, object]]:
        return self.data.get("episodes") or []  # type: ignore[return-value]

    def score(self) -> tuple[int, int, int]:
        """Most episodes with servers, then most episodes, then the sharpest cover (most pixels)."""
        cover = _image_pixels(os.path.join(self.path, "cover.jpg"))
        return sum(storage.is_episode_complete(e) for e in self.episodes), len(self.episodes), cover


def _load_copies(series_root: str) -> list[_Copy]:
    copies = []
    for series in sorted(os.listdir(series_root)):
        series_dir = os.path.join(series_root, series)
        if not os.path.isdir(series_dir):
            continue
        for info in storage.series_info_files(series_dir):
            data = storage.read_json(info)
            if isinstance(data, dict):
                copies.append(_Copy(os.path.dirname(info), data))
    return copies


def _group_series(copies: list[_Copy]) -> list[list[str]]:
    """Series folders that are the same show: they share a season_id or a main name."""
    parent: dict[str, str] = {}

    def find(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def join(a: str, b: str) -> None:
        parent[find(a)] = find(b)

    first_by_key: dict[str, str] = {}
    for c in copies:
        find(c.series)
        keys = [f"name:{storage.main_series_name(c.series)}"]
        if c.data.get("season_id") is not None:
            keys.append(f"id:{c.data['season_id']}")
        for key in keys:
            if key in first_by_key:
                join(c.series, first_by_key[key])
            else:
                first_by_key[key] = c.series

    groups: dict[str, list[str]] = collections.defaultdict(list)
    for series in parent:
        groups[find(series)].append(series)
    return [sorted(g) for g in groups.values()]


def _pick_name(series_names: list[str]) -> str:
    """Most common main name in the group; ties go to the shortest, then alphabetical."""
    counts = collections.Counter(storage.main_series_name(s) for s in series_names)
    return min(counts, key=lambda n: (-counts[n], len(n), n))


def _merge_servers(best: _Copy, others: list[_Copy]) -> int:
    """Fill episodes of `best` that have no servers from another copy. Returns how many were filled."""
    done_elsewhere = {
        str(e.get("url")): e for c in others for e in c.episodes if storage.is_episode_complete(e)
    }
    filled = 0
    for i, ep in enumerate(best.episodes):
        if not storage.is_episode_complete(ep) and str(ep.get("url")) in done_elsewhere:
            best.episodes[i] = done_elsewhere[str(ep.get("url"))]
            filled += 1
    return filled


def _move(src: str, dst: str) -> None:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    while os.path.exists(dst):
        dst += "_"
    shutil.move(src, dst)


def _discard(path: str, trash_path: str, delete: bool) -> None:
    """Remove a duplicate copy: park it in _duplicates/, or delete it for good."""
    if delete:
        shutil.rmtree(path)
    else:
        _move(path, trash_path)


def run_dedupe(job: JobManager, dry_run: bool = False, delete: bool = False, **_: object) -> None:
    """Merge duplicate series folders.

    dry_run: only report what would change, touch nothing.
    delete:  delete extra copies instead of moving them to data/_duplicates/.
    """
    root = job.paths.series_root
    trash = os.path.join(job.paths.root, "_duplicates")
    copies = _load_copies(root)
    groups = [g for g in _group_series(copies) if len(g) > 1 or _pick_name(g) != g[0]]

    job.begin_stage("Checking duplicates" if dry_run else "Merging duplicate folders", total=len(groups))
    job.log(f"Found {len(copies):,} season folders in {len({c.series for c in copies}):,} series folders.")
    if not groups:
        job.log("No duplicates found. Every show already has one folder.", "success")
        return

    by_series: dict[str, list[_Copy]] = collections.defaultdict(list)
    for c in copies:
        by_series[c.series].append(c)

    dupes = 0
    for group in groups:
        if not job.proceed():
            break
        name = storage.sanitize_name(_pick_name(group))
        target = os.path.join(root, name)
        members = [c for s in group for c in by_series[s]]

        # Same season in several folders: keep the most complete copy, drop the rest.
        by_id: dict[str, list[_Copy]] = collections.defaultdict(list)
        keep: list[_Copy] = []
        for c in members:
            sid = c.data.get("season_id")
            (by_id[str(sid)] if sid is not None else keep).append(c)
        group_dupes = 0
        for same in by_id.values():
            best = max(same, key=_Copy.score)
            others = [c for c in same if c is not best]
            keep.append(best)
            group_dupes += len(others)
            if dry_run:
                continue
            if _merge_servers(best, others):
                storage.write_json(os.path.join(best.path, "info.json"), best.data)
            for c in others:
                _discard(c.path, os.path.join(trash, c.series, os.path.basename(c.path)), delete)
        dupes += group_dupes

        if dry_run:
            job.tick()
            job.log(f"Would merge into '{name}': {', '.join(group)} ({group_dupes} duplicate seasons)", "warn")
            continue

        # Move every kept season into the show's folder, renamed after the show.
        os.makedirs(target, exist_ok=True)
        for c in keep:
            season_name = str(c.data.get("season_name") or os.path.basename(c.path))
            folder = storage.season_folder_name(target, name, season_name, c.data.get("season_id"))
            dst = os.path.join(target, folder)
            if os.path.normcase(os.path.abspath(dst)) != os.path.normcase(os.path.abspath(c.path)):
                _move(c.path, dst)

        # Old series folders are now empty (or hold only leftovers).
        for s in group:
            old = os.path.join(root, s)
            if os.path.normcase(old) == os.path.normcase(target) or not os.path.isdir(old):
                continue
            if os.listdir(old):
                _discard(old, os.path.join(trash, s + " (leftovers)"), delete)
            else:
                os.rmdir(old)

        job.tick()
        job.log(f"Merged into '{name}': {', '.join(group)}", "success")

    if dry_run:
        job.log(f"Preview: {len(groups):,} shows to merge, {dupes:,} duplicate season copies. Nothing was changed.", "success")
    else:
        where = "deleted" if delete else "moved to data/_duplicates/"
        job.log(f"Done: {len(groups):,} shows merged, {dupes:,} duplicate season copies {where}.", "success")
