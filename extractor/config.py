"""Fixed settings: site URLs, request headers and where data is stored."""

import os

# ---- Site
SERIES_LIST_URL = "https://u.3seq.cam/video/series/"
DEFAULT_THEME_PATH = "/wp-content/themes/vo2025"  # used when a page doesn't expose its theme dir

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

# ---- Network
REQUEST_TIMEOUT = 25  # seconds
REQUEST_RETRIES = 3

# ---- Jobs
DEFAULT_WORKERS = 6
MAX_WORKERS = 20
MAX_LOG_LINES = 400  # lines kept in memory for the dashboard

# ---- Paths
APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(APP_DIR, "data")
STATIC_DIR = os.path.join(APP_DIR, "static")


class DataPaths:
    """Every file the extractor reads or writes, all under one data folder."""

    def __init__(self, data_dir: str = DATA_DIR) -> None:
        self.root = data_dir
        self.sitemap = os.path.join(data_dir, "sitemap.json")
        self.series_root = os.path.join(data_dir, "series_download")
        self.state = os.path.join(data_dir, "state.json")
        self.log = os.path.join(data_dir, "scraper.log")
        os.makedirs(self.series_root, exist_ok=True)
