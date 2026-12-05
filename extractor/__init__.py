"""ReelCrawl3seq engine: scrape series, episodes and watch servers from the 3seq site.

Modules, from lowest to highest level:
    config       settings and data paths
    http_client  downloading with retries
    parsers      HTML → data (no network)
    site         fetch + parse: one function per thing we ask the site
    storage      files in data/: info.json, covers, checkpoint, library views
    pipeline     the extraction steps (sitemap → episodes → servers)
    dedupe       merge duplicate series folders (same season_id) into one per show
    jobs         JobManager: runs a step in the background with progress/pause/stop
"""

from .config import DataPaths
from .jobs import MODES, JobManager

__all__ = ["DataPaths", "JobManager", "MODES"]
