<div align="center">

<img src="static/assets/logo.jpg" alt="ReelCrawl3seq logo" width="96" height="96" />

# ReelCrawl3seq

**Turn a streaming catalog into clean, structured JSON: series, seasons, episodes and watch-server links, with a live web dashboard to run and monitor everything.**

### ⚡ ~200,000 HTTP requests · ~320 episodes / minute · 0 failures

| 🌐 Requests per full crawl | 🚀 Speed (6 threads) | 🎬 Episodes | ⏱️ Full crawl | 🔁 Re-run |
|:-:|:-:|:-:|:-:|:-:|
| **~200,000** | **~12 req/s**<br>~320 episodes/min | **98,567** | **~5 hours** | **minutes** |

| Step | What it requests | Requests |
|---|---|:-:|
| 1. Sitemap | 1 per listing page | **55** |
| 2. Series & episodes | 1 series page + 3 per extra season (AJAX, episode page, season page) + 1 per cover | **~5,700** |
| 3. Servers | 1 watch page + 1 AJAX call per server: **2 per episode** usually, up to 12 | **~200,000** |
| **Full crawl** | | **~200,000 HTTP requests** |

> **Fast and light by design:** no headless browser, direct calls to the site's reverse-engineered AJAX endpoints, one shared thread pool for every episode, zero dependencies, and resume from where it stopped.

<!-- Stack -->
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES%20Modules-F7DF1E?logo=javascript&logoColor=black)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JSON](https://img.shields.io/badge/Data-JSON-000000?logo=json&logoColor=white)
![REST API](https://img.shields.io/badge/REST-JSON%20API-009688)
![Dependencies](https://img.shields.io/badge/dependencies-zero-success)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

<!-- Techniques -->
![Web Scraping](https://img.shields.io/badge/Web%20Scraping-%E2%9C%94-blueviolet)
![Web Crawling](https://img.shields.io/badge/Web%20Crawling-%E2%9C%94-blueviolet)
![Reverse Engineering](https://img.shields.io/badge/Reverse%20Engineering-AJAX%20%26%20JS-critical)
![JS Analysis](https://img.shields.io/badge/JS-Deobfuscation%20%26%20Analysis-orange)
![Automation](https://img.shields.io/badge/Automation-Pipeline-informational)
![Multithreading](https://img.shields.io/badge/Concurrency-Multithreaded-blue)
![No Headless Browser](https://img.shields.io/badge/Headless%20browser-not%20needed-success)

<!-- Scale -->
![Requests](https://img.shields.io/badge/HTTP%20requests-~200K%20per%20full%20crawl-red)
![Episodes](https://img.shields.io/badge/episodes%20indexed-98%2C567-brightgreen)
![Series](https://img.shields.io/badge/series-1%2C072-brightgreen)
![Speed](https://img.shields.io/badge/speed-~12%20req%2Fs%20on%206%20threads-yellow)
![Mobile](https://img.shields.io/badge/dashboard-mobile%20ready-ff69b4)

<!-- Contact -->
[![Hire me](https://img.shields.io/badge/Hire%20me-custom%20scrapers%20%26%20automation-e11d48?style=for-the-badge)](#work-with-me)

[English](README.md) · [العربية](README.ar.md)

<img src="docs/screenshots/dashboard.png" alt="Dashboard" width="900" />

</div>

---

## Table of contents

- [Overview](#overview)
- [Showcase: what it can do](#showcase-what-it-can-do)
- [Who is it for](#who-is-it-for)
- [Who needs this kind of work](#who-needs-this-kind-of-work)
- [Features](#features)
- [Tech stack](#tech-stack)
- [Reverse engineering](#reverse-engineering)
- [Performance & scale](#performance--scale)
- [Automation](#automation)
- [Screenshots](#screenshots)
- [Quick start](#quick-start)
- [Usage](#usage)
  - [Web dashboard](#web-dashboard)
  - [Command line](#command-line)
- [How it works](#how-it-works)
- [Output format](#output-format)
- [Project structure](#project-structure)
- [Architecture](#architecture)
- [HTTP API](#http-api)
- [Configuration](#configuration)
- [Extending the project](#extending-the-project)
- [Troubleshooting](#troubleshooting)
- [Keywords](#keywords)
- [Work with me](#work-with-me)
- [Disclaimer](#disclaimer)

---

## Overview

**ReelCrawl3seq** crawls the 3seq series catalog and builds a local, organized library of everything it finds:

- every **series** on the site, with its poster, story and metadata (cast, genre, year, country…)
- every **season** of each series, each with its own cover
- every **episode**, with its title, description and duration
- every **watch server** of each episode (name → embed URL)

Everything is saved as readable JSON files plus cover images, one folder per series and season, ready to feed into your own app, website, database or analysis.

It's built for long runs over thousands of pages. It runs in parallel, **resumes** where it stopped, can be **paused and stopped** safely, and lets you **retry** only what's missing. Run it from a polished web dashboard or straight from the terminal.

> **Zero dependencies.** Pure Python standard library on the backend and plain HTML/CSS/JS on the frontend. No `pip install`, no `npm`, no build step.

## Showcase: what it can do

<table>
<tr>
<td width="50%" valign="top">

### 🗂️ Crawl a whole catalog
**55 listing pages → 1,072 series → 2,007 seasons → 98,567 episodes**, discovered automatically from a single start URL.

</td>
<td width="50%" valign="top">

### ⚡ Fast, without a browser
About **12 requests per second** on just 6 threads, or around **320 episodes a minute**, using direct calls to the site's reverse-engineered AJAX endpoints.

</td>
</tr>
<tr>
<td valign="top">

### 🔁 Never start over
Stop it, close the laptop, come back tomorrow: it **resumes** from its checkpoint and only fetches what's new or missing.

</td>
<td valign="top">

### 🎛️ Full control, live
Start, pause, resume or stop any step from the dashboard or the terminal, and watch progress, counters and logs update every second.

</td>
</tr>
<tr>
<td valign="top">

### 🔎 Find and fix gaps
Filter the library to *pending* series, open one, see exactly which episodes have no servers, and re-extract them with one click.

</td>
<td valign="top">

### 📦 Data you can use
Every season becomes a clean `info.json` plus `cover.jpg`, ready to load into an app, a database, a bot or a spreadsheet.

</td>
</tr>
</table>

<p align="center">
  <img src="docs/screenshots/library.png" alt="Library with 921 series" width="900" />
  <br/><sub><b>The library after one crawl:</b> 921 series folders with covers, completion status and progress, searchable and filterable.</sub>
</p>

<p align="center">
  <img src="docs/screenshots/servers.png" alt="Episode with 11 watch servers" width="900" />
  <br/><sub><b>Every watch server of an episode:</b> open it or copy its embed link in one click. This one has 11.</sub>
</p>

<p align="center">
  <img src="docs/screenshots/mobile-dashboard.jpg" alt="Mobile dashboard" width="240" />
  &nbsp;
  <img src="docs/screenshots/mobile-library.jpg" alt="Mobile library" width="240" />
  &nbsp;
  <img src="docs/screenshots/mobile-series.jpg" alt="Mobile series page" width="240" />
  <br/><sub><b>Fully responsive:</b> monitor a long crawl from your phone.</sub>
</p>

## Who is it for

| You are… | You'll use it to… |
|---|---|
| **A developer building a streaming catalog, app or bot** | Get a ready-made JSON dataset of series, episodes and embed links to power your frontend or API |
| **A data collector or archivist** | Keep an up-to-date local mirror of the catalog's metadata and covers, and re-sync only what changed |
| **A content or site manager** | Find episodes with missing or broken servers at a glance and re-extract them in one click |
| **A data analyst or researcher** | Study the catalog: genres, countries, release years, dubbed vs. subtitled, series length… |
| **A learner** | Study a small, cleanly layered real-world scraper: HTTP, parsing, storage, background jobs and a dashboard, each in its own module |

## Who needs this kind of work

This project is one example of a broader skill: **getting structured data out of websites that don't offer an API, and automating the work around it.** The same approach applies to almost any industry:

| Industry | Typical need |
|---|---|
| 🎬 **Streaming & media apps** | Build and keep a content catalog in sync: titles, posters, episodes, embed links |
| 🛒 **E-commerce** | Track competitor prices, stock and new products; sync supplier catalogs into your store |
| 🏠 **Real estate** | Aggregate listings from several portals into one searchable database |
| 💼 **Recruitment & HR** | Collect job postings, or company and candidate data, for matching and market insight |
| 📈 **Marketing & SEO** | Monitor competitors' content, rankings, reviews and ads |
| 📰 **News & research** | Gather articles, publications or public records for analysis and archiving |
| 🤖 **Bots & automation** | Feed Telegram or Discord bots, alerts and dashboards with fresh data automatically |
| 🧪 **QA & operations** | Detect broken links, missing content and data drift on large sites |

If you have a website you need data from, or a manual task you repeat every day, it can most likely be automated. [Let's talk](#work-with-me).

## Features

### Extraction
- **3-step pipeline:** sitemap → series & episodes → watch servers. Run each step alone or all in one go.
- **Single-series mode:** paste one series URL to download it and all its servers.
- **Multi-season aware:** every season gets its own folder, cover, story and metadata.
- **Full metadata:** title, story, poster, cast, genre, year, country, language, status…
- **Episode details:** title, description, duration (`HH:MM:SS`) and every server's embed URL.
- **Mirror-domain normalization:** links from other 3seq mirror domains are rewritten to the domain being crawled.

### Reliability
- **Parallel workers:** 1–20 threads, configurable per run.
- **Resume checkpoint:** completed series are remembered, so an interrupted run picks up where it left off.
- **Smart skip:** episodes that already have servers, duration and description are not fetched again.
- **Pause / Resume / Stop** at any time, without corrupting data.
- **Safe writes:** JSON is written to a temp file and swapped in, so a crash never leaves a half-written file.
- **Automatic retries** with backoff on network errors.
- **Full log file** of every run, downloadable from the dashboard.

### Web dashboard
- **Live monitor:** progress, processed / succeeded / failed counters, elapsed time and current stage.
- **Live console** with level filters (info, success, warn, error) and auto-scroll.
- **Library browser:** searchable, filterable (complete / pending), sortable poster grid with pagination.
- **Series page:** poster, story, metadata, season tabs and per-episode server list with *open* and *copy* buttons.
- **One-click repair:** retry a single episode, or re-extract every missing episode of a series.
- **Dark & light themes** (follows your system, with a manual toggle).
- **Responsive:** works on desktop, tablet and phone.
- **Arabic-friendly:** Arabic titles and text render right-to-left correctly inside the English UI.

### Command line
- Every dashboard action is also available from the terminal, with the same engine and the same output.

## Tech stack

| Layer | Technology | Used for |
|---|---|---|
| **Language** | Python 3.10+ | The whole engine and server, standard library only |
| **HTTP client** | `urllib.request` | Downloads with custom headers, retries and backoff |
| **Concurrency** | `concurrent.futures.ThreadPoolExecutor`, `threading` | Parallel crawling, a background job thread, pause/stop events, locks |
| **Parsing** | `re` (regular expressions), `html` | Fast HTML extraction without a DOM parser |
| **Storage** | `json`, `os` | Structured JSON output, atomic writes, cover images |
| **Web server** | `http.server.ThreadingHTTPServer` | REST-style JSON API, static files, cover images |
| **CLI** | `argparse` | Terminal commands sharing the dashboard's engine |
| **Frontend** | HTML5, CSS3 (custom properties, grid, flexbox), vanilla JavaScript (ES modules) | Single-page dashboard with a hash router, no framework and no build step |
| **UI features** | `fetch`, `<dialog>`, `localStorage`, `prefers-color-scheme` | Live polling, modals, saved preferences, dark/light themes |
| **Docs** | Markdown, Mermaid, Shields.io | This README and its diagrams |

**What it doesn't need:** Selenium, Playwright, Puppeteer, BeautifulSoup, Requests, Scrapy, Flask, React, Node.js or npm. Everything runs on a stock Python install and a browser.

## Reverse engineering

Most of the data isn't in the HTML you get from a plain request. Seasons and watch servers are loaded by the site's own JavaScript after the page opens. Instead of driving a real browser to click through them, the site's front-end JavaScript was **analyzed and de-obfuscated** to find the hidden AJAX endpoints behind it, and the scraper calls those endpoints directly.

| What we needed | What the site's JS does | What the scraper does |
|---|---|---|
| **Watch servers** | Each server button runs `getServer(el, video)` or `getServer2(el, video, serverId)`, which loads an iframe through AJAX | Reads those arguments from the button, plus the page's `vo_postID` and `themeDir` variables, and calls `…/temp/ajax/iframe.php` or `iframe2.php` itself |
| **Other seasons' episodes** | Clicking a season tab fetches its episode list through AJAX | Reads each tab's `data-season` id and calls `…/temp/ajax/seasons.php?seriesID=…` |
| **Each season's own page** | Episode pages link back to their own season's series page | Follows that link to get each season's own poster, story and metadata |
| **Duration** | Exposed as schema.org `itemprop="duration"` in ISO 8601 (`PT2H5M45S`) | Converted to `HH:MM:SS` |
| **Mirror domains** | Links point to several 3seq mirror hosts | Rewritten to the host being crawled so URLs stay consistent |

The endpoints only answer requests that look like the site's own AJAX calls, so every call sends the matching `Referer` and `X-Requested-With: XMLHttpRequest` headers.

All of this knowledge lives in two files: [`extractor/parsers.py`](extractor/parsers.py) (what to read from the HTML) and [`extractor/site.py`](extractor/site.py) (which endpoints to call). If the site changes, those are the only places to update.

## Performance & scale

Real numbers from a crawl of the live catalog:

| Metric | Value |
|---|---|
| Listing pages | **55** |
| Series discovered | **1,072** |
| Seasons | **2,007** |
| Episodes indexed | **98,567** |
| Watch servers per episode | **1 on most series, up to 11 on newer ones** |
| Step 2 speed (6 threads) | **~130 series / minute** (1,036 series in 8 min) |
| Step 3 speed (6 threads) | **~320 episodes / minute**, about **12 requests / second** (3,026 episodes in 9.4 min over two runs) |
| Failed items during these runs | **0** |

**Requests per step:**

| Step | Requests | Estimate for the full catalog |
|---|---|---|
| 1. Sitemap | 1 per listing page | **55** |
| 2. Series & episodes | 1 series page + 3 per extra season (AJAX, episode page, season page) + 1 per cover | **~5,700** |
| 3. Servers | 1 watch page + 1 AJAX call per server: **2 per episode** usually, up to 12 | **~200,000** |
| **Full crawl** | | **~200,000 HTTP requests** |

At 6 threads, a full crawl from scratch takes about 5 hours. A re-run afterwards takes minutes, because only new or missing items are fetched. Raise `--workers` to go faster, or lower it to be gentler on the site.

**Optimizations:**

- **No browser:** direct HTTP calls to the AJAX endpoints instead of rendering pages in Chromium. Each request costs a few KB, not hundreds of MB of browser memory.
- **Parallel:** a thread pool runs up to 20 requests at a time, tunable per run.
- **No idle threads:** step 3 puts every episode of every season into one shared pool, so threads never wait for the last episode of a season. This alone made it ~30% faster (245 → 320 episodes/min on the same 6 threads).
- **Each season once:** the site lists one show under several pages (one per season, dubbed, subbed, even two spellings), and every page carries all the show's seasons. Seasons are keyed by `season_id`, so each one is downloaded and scraped once, into one folder per show.
- **No wasted requests:**
  - The active season's episodes are read from the series page that's already downloaded.
  - A season whose cover is the same as the main poster reuses the bytes instead of downloading it again.
- **Incremental:** the resume checkpoint plus per-episode skipping mean a re-run only fetches what is new or missing. Re-running a finished crawl costs almost nothing.
- **Light parsing:** regular expressions over raw HTML (Python caches the compiled patterns), with no DOM tree to build.
- **Crash-safe writes:**
  - Progress is saved every 10 episodes and every 5 series.
  - Files are written atomically, so long runs never lose much work.
- **Resilient:** automatic retries with growing backoff, and one failed episode never stops the run.
- **Light dashboard:** the console only appends new log lines instead of redrawing, and the library refreshes only when a job finishes or every 10 s while running.

**Easy to run:** clone it and run `python main.py`. That's the whole setup, with no virtualenv, no packages and no config files.

## Automation

The whole pipeline runs without any clicks, so it's easy to plug into scheduled jobs, servers and other tools.

**Keep your data in sync automatically.** Run an incremental update every night. Only new episodes and missing servers are fetched.

*Windows (Task Scheduler):*
```powershell
schtasks /Create /TN "3seq nightly sync" /SC DAILY /ST 03:00 `
  /TR "python C:\path\to\ReelCrawl3seq\main.py full --workers 8"
```

*Linux / macOS (cron):*
```cron
0 3 * * *  cd /path/to/ReelCrawl3seq && python3 main.py full --workers 8 >> data/cron.log 2>&1
```

**Script it.** Exit codes tell your scripts what happened: `0` means everything succeeded and `2` means some items failed. Chain it with whatever comes next:

```bash
python main.py servers && python export_to_db.py     # only export if extraction fully succeeded
```

**Drive it over HTTP.** Start or stop jobs and read live progress from any language, bot or no-code tool (n8n, Zapier, Make…) through the [HTTP API](#http-api):

```bash
curl -X POST http://127.0.0.1:8765/api/start -H "Content-Type: application/json" -d '{"mode":"full"}'
curl http://127.0.0.1:8765/api/status        # → state, percent, succeeded, failed, logs
```

**Run it on a server.** Start the dashboard on a VPS with `--no-browser` and check on long crawls from anywhere.

> ⚠️ The dashboard has **no login**. Don't expose it to the internet with `--host 0.0.0.0`. Keep it on `127.0.0.1` and reach it through an SSH tunnel (`ssh -L 8765:127.0.0.1:8765 you@server`), or put it behind a VPN or a reverse proxy with authentication.

## Screenshots

| Live dashboard (a crawl in progress) | Series page |
|---|---|
| <img src="docs/screenshots/dashboard.png" alt="Dashboard during a crawl" /> | <img src="docs/screenshots/series.png" alt="Series details, dark" /> |

<details>
<summary><b>Light theme</b></summary>

| Library | Series page |
|---|---|
| <img src="docs/screenshots/library-light.png" alt="Library, light" /> | <img src="docs/screenshots/series-light.png" alt="Series details, light" /> |

</details>

## Quick start

**Requirements:** Python **3.10 or newer**. Nothing else.

```bash
git clone https://github.com/Mostafa3mad/ReelCrawl3seq.git
cd ReelCrawl3seq
python main.py
```

The dashboard opens at **http://127.0.0.1:8765**. Click **Run full pipeline**, or paste a series URL into **Single series**.

## Usage

### Web dashboard

```bash
python main.py                          # open the dashboard
python main.py --port 9000              # use another port
python main.py --no-browser             # don't open a browser tab
python main.py --host 0.0.0.0           # reachable from your home network only (no login!)
```

| Page | What you do there |
|---|---|
| **Dashboard** | Start a step or the full pipeline, set threads and limits, pause/resume/stop, watch the live console |
| **Library** | Browse everything downloaded, search, filter by complete/pending, open a series |
| **Series** | Read details, switch seasons, open or copy server links, retry missing episodes |

### Command line

The same engine runs headless and prints the log to your terminal:

```bash
python main.py sitemap                  # 1. list every series          → data/sitemap.json
python main.py episodes                 # 2. seasons, episodes, covers  → data/series_download/
python main.py servers                  # 3. watch-server links         → into each info.json
python main.py full                     # 1 → 2 → 3

python main.py series https://u.3seq.cam/video/series/<slug>/    # one series, end to end
python main.py retry "<series folder name>"                      # re-extract its missing episodes
python main.py dedupe                                            # merge duplicate folders into one per show
```

**Remove duplicates.** The site lists one show under several pages (one per season, dubbed, subbed, sometimes two spellings), and each page carries all the show's seasons. New runs already save each season once; for data from older runs:

```bash
python remove_duplicates.py                        # preview, then asks before changing anything
python remove_duplicates.py "E:\path\to\data"     # any data folder (or its series_download folder)
python remove_duplicates.py --dry-run              # preview only
python remove_duplicates.py --yes --delete         # no question, delete extra copies instead of moving them
```

It keeps one folder per show named after the show, keeps the most complete copy of each season (servers merged in from the other copies, sharpest poster), and moves the extra copies to `data/_duplicates/` unless you pass `--delete`.


| Option | Default | Meaning |
|---|---|---|
| `--workers N` | `6` | Parallel requests (1–20) |
| `--limit N` | none | Only process the first *N* pages / series / seasons |
| `--no-skip` | off | Redo items that are already complete |

`python main.py --help` lists everything. Exit code is `0` on success and `2` if any item failed.

## How it works

```mermaid
flowchart LR
    A[Series listing pages] -->|1. sitemap| B[(sitemap.json)]
    B -->|2. episodes| C[Series page<br/>+ season AJAX]
    C --> D[(info.json + cover.jpg<br/>per season)]
    D -->|3. servers| E[Episode watch page<br/>+ server AJAX]
    E --> D
```

1. **Sitemap:** reads the paginated series listing and saves every series URL, title, poster and status to `data/sitemap.json`.
2. **Episodes:** opens each series page, discovers its seasons (loading non-active seasons through the site's AJAX endpoint), and writes one `info.json` and `cover.jpg` per season.
3. **Servers:** opens each episode's watch page, reads its server buttons, calls the AJAX endpoint behind each one to get the embed iframe, and stores the result, along with the episode's duration and description, back in `info.json`.

## Output format

```
data/
├── sitemap.json
├── state.json                  # resume checkpoint
├── scraper.log                 # full log
└── series_download/
    └── <Series name>/
        └── <Series name> <Season name>/
            ├── cover.jpg
            └── info.json
```

<details>
<summary><b>Example <code>info.json</code></b></summary>

```json
{
  "series_title": "Series title",
  "series_url": "https://u.3seq.cam/video/series/<slug>/",
  "season_name": "Season 1",
  "season_id": "155976",
  "cover_url": "https://u.3seq.cam/wp-content/uploads/…/cover.png",
  "story": "Short synopsis…",
  "metadata": {
    "النوع": "دراما",
    "سنة الانتاج": "2026",
    "بلد الانتاج": "تركيا",
    "حالة المسلسل": "مستمر"
  },
  "episodes_count": 1,
  "episodes": [
    {
      "title": "Episode 1",
      "episode": "1",
      "url": "https://u.3seq.cam/video/<slug>-episode-01/",
      "watch_url": "https://u.3seq.cam/video/<slug>-episode-01/?do=watch",
      "description": "Episode description…",
      "duration": "02:05:45",
      "servers": {
        "vidsp": "https://…/embed-xxxx.html",
        "voe": "https://voe.sx/e/xxxx"
      }
    }
  ]
}
```

Metadata keys are kept exactly as the site writes them (in Arabic). A server whose link could not be fetched is stored as `"ERROR: …"`, and one with no link as `"N/A"`, so failures stay visible instead of disappearing.

</details>

## Project structure

```
.
├── main.py                 # Entry point: dashboard or CLI commands
├── remove_duplicates.py    # Merge duplicate series folders (preview, confirm, apply)
│
├── extractor/              # The scraping engine (no UI code)
│   ├── config.py           #   Settings: site URL, timeouts, workers, data paths
│   ├── http_client.py      #   Downloads with retries and backoff
│   ├── parsers.py          #   HTML → data. Pure functions, no network
│   ├── site.py             #   One function per question we ask the site
│   ├── storage.py          #   Files in data/: JSON, covers, checkpoint, library views
│   ├── pipeline.py         #   The extraction steps
│   └── jobs.py             #   JobManager: background runs, progress, logs, pause/stop
│
├── web/
│   └── server.py           # HTTP server: JSON API + static files + covers
│
├── static/                 # Dashboard frontend (no build step)
│   ├── index.html
│   ├── css/app.css         #   Design tokens, light/dark themes, components
│   ├── assets/logo.jpg
│   └── js/
│       ├── main.js         #   Hash router, sidebar, theme toggle
│       ├── api.js          #   API client
│       ├── store.js        #   Shared state + status polling
│       ├── ui.js           #   Escaping, toasts, dialogs, icons
│       └── pages/          #   dashboard.js · library.js · series.js
│
├── docs/screenshots/       # Images used in this README
└── data/                   # Generated output (git-ignored)
```

## Architecture

The engine is layered so that each layer only knows about the ones below it:

```mermaid
flowchart TD
    M[main.py] --> W[web/server.py]
    M --> J
    W --> J[extractor/jobs.py<br/><i>state · progress · pause/stop</i>]
    J --> P[extractor/pipeline.py<br/><i>the steps</i>]
    P --> S[extractor/site.py<br/><i>talk to the site</i>]
    P --> ST[extractor/storage.py<br/><i>files on disk</i>]
    S --> H[extractor/http_client.py]
    S --> PR[extractor/parsers.py<br/><i>HTML → data</i>]
```

| If you want to… | Edit |
|---|---|
| Adapt to a change in the site's HTML | `extractor/parsers.py` |
| Change how or where data is saved | `extractor/storage.py` |
| Add a new step / job | a `run_…` function in `pipeline.py` + one line in `MODES` in `jobs.py` |
| Add an API endpoint | a handler + one line in `ROUTES` in `web/server.py` |
| Change a dashboard page | `static/js/pages/<page>.js` |
| Change the look | `static/css/app.css` (colors are tokens at the top) |

## HTTP API

The dashboard is a thin client over a small JSON API, which you can also script against.

| Method | Path | Body / query | Returns |
|---|---|---|---|
| `GET` | `/api/status` | – | Job state, progress counters, recent log lines |
| `GET` | `/api/series` | – | Summary of every downloaded series |
| `GET` | `/api/series-detail` | `?name=<folder>` | All seasons and episodes of one series |
| `POST` | `/api/start` | `{mode, workers, limit, skip_existing, series_url}` | Starts a job |
| `POST` | `/api/pause` · `/api/resume` · `/api/stop` | – | Controls the running job |
| `POST` | `/api/reset-state` | – | Clears the resume checkpoint |
| `POST` | `/api/retry-episode` | `{series, season, episode_url}` | Re-extracts one episode immediately |
| `GET` | `/api/logs/download` | – | The full `scraper.log` |
| `GET` | `/covers/<path>` | – | A cover image from `data/series_download` |

`mode` is one of `sitemap`, `episodes`, `servers`, `full`, `single_series` (needs `series_url`) or `retry_series` (needs `series_url` = series folder name). Errors return `{"ok": false, "error": "…"}` with a 4xx/5xx status.

```bash
curl -X POST http://127.0.0.1:8765/api/start \
     -H "Content-Type: application/json" \
     -d '{"mode": "servers", "workers": 8}'
```

## Configuration

All settings live in [`extractor/config.py`](extractor/config.py):

| Setting | Default | Purpose |
|---|---|---|
| `SERIES_LIST_URL` | `https://u.3seq.cam/video/series/` | Where the crawl starts. Change this if the site moves domain |
| `REQUEST_TIMEOUT` | `25` s | Per-request timeout |
| `REQUEST_RETRIES` | `3` | Attempts per request, with growing backoff |
| `DEFAULT_WORKERS` / `MAX_WORKERS` | `6` / `20` | Thread pool size |
| `MAX_LOG_LINES` | `400` | Log lines kept in memory for the dashboard (the file keeps everything) |
| `DATA_DIR` | `./data` | Where all output goes |

## Extending the project

**Adding a new pipeline step**

```python
# extractor/pipeline.py
def run_covers_only(job, workers, skip_existing=True, limit=None, **_):
    files = storage.find_info_files(job.paths.series_root)
    job.begin_stage("Refreshing covers", total=len(files))
    for path in files:
        if not job.proceed():          # honours pause / stop
            break
        ...                            # do the work
        job.tick()                     # +1 progress
        job.log(f"Updated {path}", "success")
```

```python
# extractor/jobs.py
MODES = { ..., "covers": pipeline.run_covers_only }
```

It is now available through `POST /api/start {"mode": "covers"}`. Add it to `COMMANDS` in `main.py` to get a CLI command too.

## Troubleshooting

| Problem | Fix |
|---|---|
| The page shows *"Server not running"* | You opened `index.html` directly. Run `python main.py` and use `http://127.0.0.1:8765` |
| `Address already in use` | Another instance is running. Close it or use `--port 9000` |
| *"sitemap.json not found"* | Run step 1 (**Fetch sitemap**) before step 2 |
| Many `Failed to fetch` errors | The site is rate-limiting you. Lower `--workers`, then rerun. Finished items are skipped |
| The same show appears in several folders | Data from an older version. Run `python remove_duplicates.py` (or **Merge duplicates** in the dashboard): one folder per show, extra copies go to `data/_duplicates/` |
| A run seems to skip everything | Items are already complete. Use **Reset checkpoint** or `--no-skip` to redo them |
| Episodes show *"No servers extracted yet"* | Open the series and click **Re-extract missing**, or **Retry** on one episode |
| Nothing parses after a site update | The site changed its markup. Update the matching function in `extractor/parsers.py` |

## Keywords

`web scraping` · `web crawler` · `scraper` · `data extraction` · `reverse engineering` · `AJAX reverse engineering` · `JavaScript deobfuscation` · `JS analysis` · `automation` · `pipeline` · `ETL` · `multithreading` · `concurrency` · `thread pool` · `regex parsing` · `HTML parsing` · `REST API` · `JSON` · `dashboard` · `admin panel` · `single-page app` · `vanilla JS` · `Python` · `zero dependencies` · `no Selenium` · `headless-free scraping` · `streaming catalog` · `video embeds` · `Arabic content` · `RTL` · `resume / checkpoint` · `CLI`

## Work with me

<div align="center">

### Need data from a website, or a task automated?

I build **custom scrapers, crawlers and automation tools** like this one: fast, reliable, documented, and easy to hand over.

</div>

**What I can build for you**

| Service | Examples |
|---|---|
| 🕷️ **Custom web scrapers & crawlers** | Product catalogs, listings, directories, media libraries, prices, reviews |
| 🔍 **Reverse engineering of websites** | Find the hidden AJAX/API endpoints behind JavaScript-heavy pages and call them directly, with no browser needed |
| 🧩 **JavaScript analysis & de-obfuscation** | Understand minified or obfuscated front-end code to see how a site loads its data |
| ⚙️ **Automation & scheduled pipelines** | Nightly syncs, change detection, alerts, report generation |
| 📊 **Dashboards & admin panels** | Live monitoring and control panels like the one in this repo |
| 🔌 **APIs & integrations** | Turn scraped data into a REST API, or push it to a database, Google Sheets, Telegram or Discord |
| 🧹 **Data cleaning & export** | JSON, CSV, Excel, SQL, deduplicated and normalized |

**How I work**
- ✅ Clean, modular code you can maintain, like this repo
- ✅ Resume-safe, parallel and fault-tolerant by default
- ✅ Clear documentation and a handover walkthrough
- ✅ Respectful request rates, and the target site's terms are always taken into account

**Get in touch**

<p align="center">
  <a href="mailto:mostafa.3mad.salah@gmail.com"><img src="https://img.shields.io/badge/Email-mostafa.3mad.salah%40gmail.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" /></a>
  <a href="https://wa.me/201063291206"><img src="https://img.shields.io/badge/WhatsApp-%2B20%20106%20329%201206-25D366?style=for-the-badge&logo=whatsapp&logoColor=white" alt="WhatsApp" /></a>
  <br/>
  <a href="https://www.linkedin.com/in/mostafa--emad"><img src="https://img.shields.io/badge/LinkedIn-mostafa----emad-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  <a href="https://x.com/mostafa___emad"><img src="https://img.shields.io/badge/X-%40mostafa______emad-000000?style=for-the-badge&logo=x&logoColor=white" alt="X" /></a>
  <a href="https://www.tiktok.com/@mostafa__3mad"><img src="https://img.shields.io/badge/TikTok-%40mostafa____3mad-000000?style=for-the-badge&logo=tiktok&logoColor=white" alt="TikTok" /></a>
  <a href="https://github.com/Mostafa3mad"><img src="https://img.shields.io/badge/GitHub-Mostafa3mad-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" /></a>
</p>

| | |
|---|---|
| 📧 **Email** | [mostafa.3mad.salah@gmail.com](mailto:mostafa.3mad.salah@gmail.com) |
| 💬 **WhatsApp** | [+20 106 329 1206](https://wa.me/201063291206) |
| 💼 **LinkedIn** | [linkedin.com/in/mostafa--emad](https://www.linkedin.com/in/mostafa--emad) |
| 𝕏 **X (Twitter)** | [@mostafa___emad](https://x.com/mostafa___emad) |
| 🎵 **TikTok** | [@mostafa__3mad](https://www.tiktok.com/@mostafa__3mad) |
| 🐙 **GitHub** | [github.com/Mostafa3mad](https://github.com/Mostafa3mad) |

> Found a bug or have an idea for this project? [Open an issue](../../issues). Pull requests are welcome.

<div align="center">

Developed by **Mostafa Emad** · If this project helped you, consider giving it a ⭐

</div>

## Disclaimer

This project is provided **for educational and personal research purposes only**.

- It does **not** host, store or distribute any video content. It only collects publicly visible page metadata and links.
- All series titles, posters, descriptions and media belong to their respective owners.
- You are responsible for how you use this tool and the data it produces. Respect the target site's terms of service and `robots.txt`, keep request rates reasonable, and follow the copyright laws of your country.
- The author is not affiliated with 3seq or with any of the linked hosting services.
