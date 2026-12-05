"""Reading and writing the data folder.

Layout on disk:
    data/series_download/<series>/<series season>/info.json
                                                 /cover.jpg
"""

import json
import os
import re

# ---------------------------------------------------------------- names & paths


def sanitize_name(name: str, fallback: str = "unknown") -> str:
    """Make a string safe to use as a Windows folder name."""
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", name)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    return cleaned or fallback


def strip_dub_sub_suffix(title: str) -> str:
    """'مسلسل X مترجم' → 'مسلسل X', so subbed/dubbed versions share one folder."""
    cleaned = re.sub(r"(?:\s*[-–—]?\s*(?:مترجمة|مترجم|مدبلجة|مدبلج))+\s*$", "", title)
    return cleaned.strip(" -–—") or title


_SEASON_PART = re.compile(r"\s+(?:ال)?موسم(?:\s.*)?$")


def main_series_name(title: str) -> str:
    """The show's own name, without season or dub/sub words.

    'مسلسل أبي الموسم الثاني مدبلج' → 'مسلسل أبي'. The site lists one show under
    several pages like these, so they must all map to the same folder.
    """
    name = strip_dub_sub_suffix(title)
    short = strip_dub_sub_suffix(_SEASON_PART.sub("", name).strip(" -–—"))
    return short if short and short != "مسلسل" else name


def season_folder_name(series_dir: str, series_name: str, season_name: str, season_id: object) -> str:
    """Folder for one season inside its series folder, never clashing with a different season."""
    folder = sanitize_name(f"{series_name} {season_name}")
    path = os.path.join(series_dir, folder)
    existing = read_json(os.path.join(path, "info.json"))
    if os.path.isdir(path) and isinstance(existing, dict) and str(existing.get("season_id")) != str(season_id):
        folder = sanitize_name(f"{folder} ({season_id})")
    return folder


def safe_join(root: str, *parts: str) -> str | None:
    """Join under `root`, or None if the result would escape it (e.g. '../')."""
    root_abs = os.path.abspath(root)
    full = os.path.abspath(os.path.join(root_abs, *(p.lstrip("/\\") for p in parts)))
    return full if full.startswith(root_abs + os.sep) else None


# ---------------------------------------------------------------- JSON files


def read_json(path: str, default: object = None) -> object:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_json(path: str, data: object) -> None:
    """Write via a temp file so a crash never leaves a half-written file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


# ---------------------------------------------------------------- episodes


def is_episode_complete(ep: dict[str, object]) -> bool:
    return bool(ep.get("servers") and ep.get("duration") and ep.get("description"))


def apply_episode_data(ep: dict[str, object], found: dict[str, object], keep_old_servers: bool = True) -> None:
    """Copy freshly extracted fields onto an episode, keeping old values where nothing new was found."""
    if found.get("title"):
        ep["title"] = found["title"]
    for key in ("description", "duration"):
        if found.get(key) is not None:
            ep[key] = found[key]
    if found.get("servers") or not keep_old_servers:
        ep["servers"] = found.get("servers") or {}


def merge_episodes(fresh: list[dict[str, object]], info_path: str) -> list[dict[str, object]]:
    """Keep already-extracted episodes (those with servers) from an existing info.json."""
    old = read_json(info_path, {})
    old_by_url = {
        str(ep["url"]): ep
        for ep in (old.get("episodes", []) if isinstance(old, dict) else [])
        if ep.get("url")
    }
    merged = []
    for ep in fresh:
        prev = old_by_url.get(str(ep["url"]))
        merged.append(prev if prev and prev.get("servers") else ep)
    return merged


# ---------------------------------------------------------------- finding files


def find_info_files(root: str) -> list[str]:
    """Every info.json anywhere under `root`, sorted."""
    found = [
        os.path.join(dirpath, "info.json")
        for dirpath, _, files in os.walk(root)
        if "info.json" in files
    ]
    return sorted(found)


def season_index(series_root: str) -> dict[str, str]:
    """season_id → its season folder, for every downloaded season that has an id."""
    index: dict[str, str] = {}
    for path in find_info_files(series_root):
        data = read_json(path)
        if isinstance(data, dict) and data.get("season_id") is not None:
            index.setdefault(str(data["season_id"]), os.path.dirname(path))
    return index


def series_info_files(series_dir: str) -> list[str]:
    """info.json of each season folder directly inside one series folder."""
    paths = (os.path.join(series_dir, d, "info.json") for d in sorted(os.listdir(series_dir)))
    return [p for p in paths if os.path.isfile(p)]


# ---------------------------------------------------------------- library views (used by the dashboard)


def scan_downloaded_series(series_root: str) -> list[dict[str, object]]:
    """Summary of every downloaded series, for the Library page."""
    result: list[dict[str, object]] = []
    if not os.path.isdir(series_root):
        return result

    for name in sorted(os.listdir(series_root)):
        series_dir = os.path.join(series_root, name)
        if not os.path.isdir(series_dir):
            continue
        seasons: list[dict[str, object]] = []
        cover: str | None = None
        for info_path in series_info_files(series_dir):
            info = read_json(info_path)
            if not isinstance(info, dict):
                continue
            folder = os.path.basename(os.path.dirname(info_path))
            if cover is None and os.path.isfile(os.path.join(series_dir, folder, "cover.jpg")):
                cover = f"{name}/{folder}/cover.jpg"
            eps = info.get("episodes", [])
            seasons.append({
                "folder": folder,
                "season_name": info.get("season_name"),
                "episodes_count": len(eps),
                "with_servers": sum(1 for e in eps if e.get("servers")),
                "series_url": info.get("series_url"),
            })
        if seasons:
            result.append({
                "name": name,
                "cover": cover,
                "seasons": seasons,
                "total_episodes": sum(s["episodes_count"] for s in seasons),
                "total_with_servers": sum(s["with_servers"] for s in seasons),
            })
    return result


def load_series_detail(series_root: str, name: str) -> dict[str, object] | None:
    """Full info.json of every season of one series, for the series page."""
    series_dir = safe_join(series_root, name) if name else None
    if not series_dir or not os.path.isdir(series_dir):
        return None

    seasons: list[dict[str, object]] = []
    for info_path in series_info_files(series_dir):
        info = read_json(info_path)
        if not isinstance(info, dict):
            continue
        folder = os.path.basename(os.path.dirname(info_path))
        has_cover = os.path.isfile(os.path.join(series_dir, folder, "cover.jpg"))
        info["folder"] = folder
        info["local_cover"] = f"{name}/{folder}/cover.jpg" if has_cover else None
        seasons.append(info)
    return {"name": name, "seasons": seasons}


# ---------------------------------------------------------------- resume checkpoint


def load_completed_series(state_path: str) -> set[str]:
    data = read_json(state_path, {})
    return set(data.get("completed_series", [])) if isinstance(data, dict) else set()


def save_completed_series(state_path: str, urls: set[str]) -> None:
    write_json(state_path, {"completed_series": sorted(urls)})
