"""Talking to the 3seq site: fetch a page, then hand it to the parsers.

Each function here is one "question" we ask the site (list a page of series,
get a season's episodes, get an episode's servers…).
"""

import urllib.parse

from . import parsers
from .config import DEFAULT_THEME_PATH, SERIES_LIST_URL
from .http_client import ajax_headers, fetch_html


# ---------------------------------------------------------------- series list


def series_list_page_url(page: int) -> str:
    return SERIES_LIST_URL if page == 1 else f"{SERIES_LIST_URL.rstrip('/')}/page/{page}/"


def fetch_series_list_page(page: int) -> list[dict[str, object]]:
    return parsers.parse_series_page(fetch_html(series_list_page_url(page)), page)


# ---------------------------------------------------------------- series & seasons


class SeriesPage:
    """A downloaded series page and what we parsed from it."""

    def __init__(self, url: str) -> None:
        self.url = url
        self.host = urllib.parse.urlparse(url).netloc
        self.html = fetch_html(url)
        self.details = parsers.parse_series_details(self.html)

    @property
    def theme_dir(self) -> str:
        return str(self.details["theme_dir"] or f"https://{self.host}{DEFAULT_THEME_PATH}")

    def seasons(self) -> list[dict[str, object]]:
        # A series with no season tabs is a single season shown on the page itself.
        return self.details["seasons"] or [{"id": None, "name": "الموسم 1", "active": True}]  # type: ignore[return-value]

    def season_episodes(self, season: dict[str, object]) -> list[dict[str, object]]:
        """Episodes of one season: the active one is already on the page, others come via AJAX."""
        if season.get("active"):
            return parsers.parse_episodes_from_eplist(parsers.find_eplist(self.html), self.host)
        if season.get("id"):
            url = f"{self.theme_dir}/temp/ajax/seasons.php?seriesID={season['id']}"
            return parsers.parse_episodes_from_eplist(fetch_html(url, ajax_headers(self.url)), self.host)
        return []

    def season_url(self, episodes: list[dict[str, object]]) -> str:
        """Each season has its own series page; find it through its first episode."""
        if not episodes or not episodes[0].get("url"):
            return self.url
        try:
            found = parsers.find_series_link(fetch_html(str(episodes[0]["url"])), self.host)
            return found or self.url
        except Exception:
            return self.url


def fetch_series_details(url: str) -> dict[str, object]:
    return parsers.parse_series_details(fetch_html(url))


# ---------------------------------------------------------------- episodes


def extract_episode(watch_url: str) -> dict[str, object]:
    """Open an episode's watch page → {title, description, duration, servers}.

    `servers` maps the server's name to its embed URL. A server whose AJAX call
    fails is stored as "ERROR: …", and one with no URL at all as "N/A", so it
    is visible in the data rather than silently dropped.
    """
    page_html = fetch_html(watch_url)
    title, description = parsers.parse_title_and_description(page_html)
    result: dict[str, object] = {
        "title": title,
        "description": description,
        "duration": parsers.parse_duration(page_html),
        "servers": {},
    }

    theme_dir = parsers.find_theme_dir(page_html)
    post_id = parsers.find_post_id(page_html)
    if not theme_dir or not post_id:
        return result

    servers: dict[str, str] = {}
    for btn in parsers.parse_server_buttons(page_html):
        if btn["server_id"]:
            query = urllib.parse.urlencode({"id": post_id, "video": btn["video"], "serverId": btn["server_id"]})
            ajax_url = f"{theme_dir}/temp/ajax/iframe2.php?{query}"
        else:
            query = urllib.parse.urlencode({"id": post_id, "video": btn["video"]})
            ajax_url = f"{theme_dir}/temp/ajax/iframe.php?{query}"

        try:
            embed = parsers.extract_iframe_src(fetch_html(ajax_url, ajax_headers(watch_url)))
        except Exception as exc:
            embed = f"ERROR: {exc}"
        if not embed and btn["active"]:
            embed = parsers.find_inline_player(page_html)

        servers[_unique_key(servers, str(btn["name"]))] = embed or "N/A"

    result["servers"] = servers
    return result


def _unique_key(existing: dict[str, str], name: str) -> str:
    key, n = name, 2
    while key in existing:
        key, n = f"{name}_{n}", n + 1
    return key
