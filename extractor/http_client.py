"""Downloading pages and files, with retries."""

import time
import urllib.error
import urllib.request

from .config import REQUEST_RETRIES, REQUEST_TIMEOUT, USER_AGENT


def fetch_bytes(
    url: str,
    headers: dict[str, str] | None = None,
    retries: int = REQUEST_RETRIES,
    timeout: int = REQUEST_TIMEOUT,
) -> bytes:
    req_headers = {"User-Agent": USER_AGENT, **(headers or {})}
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=req_headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError) as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(1.2 * attempt)
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def fetch_html(url: str, headers: dict[str, str] | None = None) -> str:
    return fetch_bytes(url, headers=headers).decode("utf-8", errors="replace")


def ajax_headers(referer: str) -> dict[str, str]:
    """Headers the site expects on its AJAX endpoints."""
    return {"Referer": referer, "X-Requested-With": "XMLHttpRequest"}
