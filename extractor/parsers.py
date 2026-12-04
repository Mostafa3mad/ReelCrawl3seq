"""Turning the site's HTML into plain data.

Everything here is pure: it takes HTML text and returns dicts/lists/strings.
No network calls and no file access, so if the site changes its markup,
this is the only file that needs updating.
"""

import html
import re
import urllib.parse

FLAGS = re.IGNORECASE | re.DOTALL


# ---------------------------------------------------------------- text helpers


def strip_tags(fragment: str, sep: str = "") -> str:
    return re.sub(r"<[^>]+>", sep, fragment)


def clean_text(fragment: str) -> str:
    """Tags removed, entities decoded, whitespace collapsed."""
    return re.sub(r"\s+", " ", html.unescape(strip_tags(fragment, " "))).strip()


def normalize_host(url: str, target_host: str) -> str:
    """The site uses several 3seq mirrors; rewrite links to the one we're crawling."""
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc and parsed.netloc != target_host and "3seq." in parsed.netloc:
        return urllib.parse.urlunparse(parsed._replace(netloc=target_host))
    return url


def find_theme_dir(page_html: str) -> str | None:
    m = re.search(r'(?:themeDir|vo_theme_dir)\s*=\s*["\']([^"\']+)["\']', page_html)
    return m.group(1).rstrip("/") if m else None


# ---------------------------------------------------------------- series list (sitemap)


def detect_total_pages(page_html: str) -> int:
    pages = [int(p) for p in re.findall(r"/page/(\d+)/", page_html)]
    return max(pages) if pages else 1


def parse_series_page(page_html: str, page_num: int) -> list[dict[str, object]]:
    """One page of the series listing → [{title, url, status, image, page}]."""
    container = re.search(
        r'<div[^>]*id=["\']load-post-(?:movies|episodes)["\'][^>]*>(.*?)<div[^>]*class=["\'][^"\']*navigation',
        page_html,
        FLAGS,
    )
    scope = container.group(1) if container else page_html
    articles = re.findall(
        r"<article[^>]*class=[\"'][^\"']*post(?:Ep)?[^\"']*[\"'][^>]*>(.*?)</article>", scope, FLAGS
    )

    items: list[dict[str, object]] = []
    for block in articles:
        link = re.search(
            r'<a[^>]+href=["\']([^"\']+)["\'][^>]*?(?:title=["\']([^"\']*)["\'])?[^>]*>', block, FLAGS
        )
        if not link:
            continue

        title_m = re.search(r'<div[^>]*class=["\']title["\'][^>]*>(.*?)</div>', block, FLAGS)
        if title_m:
            title = html.unescape(strip_tags(title_m.group(1)).strip())
        else:
            title = html.unescape((link.group(2) or "").strip())

        img_m = re.search(
            r'background-image\s*:\s*url\(([^)]+)\)|data-img=["\']([^"\']+)["\']', block, re.IGNORECASE
        )
        image = html.unescape((img_m.group(1) or img_m.group(2)).strip(" \"'")) if img_m else None

        status = None
        season_m = re.search(r'<div[^>]*class=["\']seasonName["\'][^>]*>(.*?)</div>', block, FLAGS)
        if season_m:
            spans = re.findall(r"<span>(.*?)</span>", season_m.group(1), FLAGS)
            if spans:
                status = html.unescape(spans[-1].strip())

        items.append({
            "title": title,
            "url": html.unescape(link.group(1).strip()),
            "status": status,
            "image": image,
            "page": page_num,
        })
    return items


# ---------------------------------------------------------------- series page


def parse_series_details(page_html: str) -> dict[str, object]:
    """Series page → {title, poster_url, story, meta, theme_dir, seasons}."""
    title_m = re.search(r"<h1[^>]*>\s*<a[^>]*>(.*?)</a>\s*</h1>", page_html, FLAGS)
    poster_m = re.search(
        r'<div[^>]*class=["\']poster["\'][^>]*>.*?<img[^>]+src=["\']([^"\']+)["\']', page_html, FLAGS
    )
    story_m = re.search(r'<h3[^>]*class=["\']story["\'][^>]*>(.*?)</h3>', page_html, FLAGS)

    meta: dict[str, str] = {}
    for block in re.findall(r'<div[^>]*class=["\']getMeta["\'][^>]*>(.*?)</div>', page_html, FLAGS):
        label = re.search(r"<label>(.*?)</label>", block, FLAGS)
        value = re.search(r"<span>(.*?)</span>", block, FLAGS)
        if label and value:
            k = html.unescape(strip_tags(label.group(1))).strip(" :‏")
            v = clean_text(value.group(1))
            if k and v:
                meta[k] = v

    seasons: list[dict[str, object]] = []
    seasons_ul = re.search(
        r'<ul[^>]*class=["\'][^"\']*listSeasons[^"\']*["\'][^>]*>(.*?)</ul>', page_html, FLAGS
    )
    if seasons_ul:
        for attrs, raw_name in re.findall(r"<li([^>]*)>(.*?)</li>", seasons_ul.group(1), FLAGS):
            id_m = re.search(r'data-season=["\'](\d+)["\']', attrs, re.IGNORECASE)
            if not id_m:
                continue
            name = html.unescape(strip_tags(raw_name)).strip()
            seasons.append({
                "id": id_m.group(1),
                "name": name or f"Season {len(seasons) + 1}",
                "active": "active" in attrs.lower(),
            })

    return {
        "title": html.unescape(strip_tags(title_m.group(1)).strip()) if title_m else None,
        "poster_url": html.unescape(poster_m.group(1).strip()) if poster_m else None,
        "story": clean_text(story_m.group(1)) if story_m else None,
        "meta": meta,
        "theme_dir": find_theme_dir(page_html),
        "seasons": seasons,
    }


def find_eplist(page_html: str) -> str:
    """The episode-list block of the currently shown season (falls back to the whole page)."""
    m = re.search(r'<ul[^>]*class=["\'][^"\']*eplist[^"\']*["\'][^>]*>(.*?)</ul>', page_html, FLAGS)
    return m.group(1) if m else page_html


def parse_episodes_from_eplist(fragment: str, target_host: str) -> list[dict[str, object]]:
    """Episode list HTML → [{title, episode, url, watch_url}], de-duplicated by URL."""
    pattern = re.compile(
        r'<a[^>]*class=["\'][^"\']*epNum[^"\']*["\'][^>]*href=["\']([^"\']+)["\'][^>]*?(?:title=["\']([^"\']*)["\'])?[^>]*>(.*?)</a>',
        FLAGS,
    )
    episodes: list[dict[str, object]] = []
    seen: set[str] = set()
    for href, attr_title, inner in pattern.findall(fragment):
        url = normalize_host(html.unescape(href.strip()), target_host)
        if url in seen:
            continue
        seen.add(url)

        num_m = re.search(r"<span>(.*?)</span>", inner, FLAGS)
        num = html.unescape(strip_tags(num_m.group(1)).strip()) if num_m else None
        if attr_title:
            title = html.unescape(attr_title.strip())
        else:
            title = f"الحلقة {num}" if num else ""

        episodes.append({"title": title, "episode": num, "url": url, "watch_url": watch_url_for(url)})
    return episodes


def watch_url_for(episode_url: str) -> str:
    return episode_url.rstrip("/") + "/?do=watch"


def find_series_link(episode_html: str, target_host: str) -> str | None:
    """An episode page links back to its own season's series page; return that link."""
    story_m = re.search(r'<h3[^>]*class=["\']story["\'][^>]*>(.*?)</h3>', episode_html, FLAGS)
    scope = story_m.group(1) if story_m else episode_html
    link = re.search(r'<a[^>]+href=["\'](https?://[^"\']+/video/series/[^"\']+)["\']', scope, re.IGNORECASE)
    if not link:
        return None
    found = normalize_host(html.unescape(link.group(1).strip()), target_host)
    if found.rstrip("/") == f"https://{target_host}/video/series":
        return None  # generic "all series" link, not a specific one
    return found


# ---------------------------------------------------------------- watch page


def parse_duration(page_html: str) -> str | None:
    """<meta itemprop="duration" content="PT2H5M45S"> → "02:05:45"."""
    m = re.search(
        r'<meta[^>]+itemprop=["\']duration["\'][^>]+content=["\']([^"\']+)["\']', page_html, re.IGNORECASE
    ) or re.search(
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+itemprop=["\']duration["\']', page_html, re.IGNORECASE
    )
    if not m:
        return None
    raw = m.group(1).strip()
    iso = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", raw, re.IGNORECASE)
    if not iso:
        return raw
    h, mnt, s = (int(x or 0) for x in iso.groups())
    return f"{h:02d}:{mnt:02d}:{s:02d}"


def parse_title_and_description(page_html: str) -> tuple[str | None, str | None]:
    title_m = re.search(r"<title>(.*?)</title>", page_html, FLAGS) or re.search(
        r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']', page_html, re.IGNORECASE
    )
    desc_m = re.search(
        r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)["\']', page_html, FLAGS
    ) or re.search(
        r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\']([^"\']*)["\']', page_html, FLAGS
    )
    collapse = lambda m: html.unescape(re.sub(r"\s+", " ", m.group(1)).strip()) if m else None  # noqa: E731
    return collapse(title_m), collapse(desc_m)


def find_post_id(page_html: str) -> str | None:
    m = re.search(r'vo_postID\s*=\s*["\'](\d+)["\']', page_html)
    return m.group(1) if m else None


def parse_server_buttons(page_html: str) -> list[dict[str, object]]:
    """The watch page's server list → [{name, active, video, server_id}].

    Each button calls getServer(…, video) or getServer2(…, video, serverId) in JS;
    we read those numbers to build the AJAX URL that returns the embed iframe.
    Buttons without either call are skipped.
    """
    list_m = re.search(
        r'<ul[^>]*class=["\'][^"\']*serversList[^"\']*["\'][^>]*>(.*?)</ul>', page_html, FLAGS
    )
    if not list_m:
        return []

    buttons: list[dict[str, object]] = []
    for attrs, raw_name in re.findall(r"<li([^>]*)>(.*?)</li>", list_m.group(1), FLAGS):
        m2 = re.search(r"getServer2\s*\([^,]+,\s*(\d+)\s*,\s*(\d+)\s*\)", attrs, re.IGNORECASE)
        m1 = re.search(r"getServer\s*\([^,]+,\s*(\d+)\s*\)", attrs, re.IGNORECASE)
        if not (m2 or m1):
            continue
        buttons.append({
            "name": html.unescape(strip_tags(raw_name)).strip() or f"server_{len(buttons) + 1}",
            "active": "active" in attrs.lower(),
            "video": (m2 or m1).group(1),
            "server_id": m2.group(2) if m2 else None,
        })
    return buttons


def extract_iframe_src(fragment: str) -> str | None:
    m = re.search(r'<iframe[^>]+src=["\']([^"\']+)["\']', fragment, re.IGNORECASE)
    return html.unescape(m.group(1).strip()) if m else None


def find_inline_player(page_html: str) -> str | None:
    """The iframe already embedded on the page for the active server."""
    m = re.search(r'<div[^>]*class=["\'][^"\']*watch[^"\']*["\'][^>]*>(.*?)</div>', page_html, FLAGS)
    return extract_iframe_src(m.group(1)) if m else None
