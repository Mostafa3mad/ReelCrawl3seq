"""Remove duplicate series folders: one folder per show, each season (season_id) once.

The site lists one show under several pages (one per season, dubbed, subbed,
sometimes two spellings), and each page carries all the show's seasons, so
older runs saved the same season in several folders. This script merges them:
it keeps the most complete copy of each season (servers merged in from the
others, sharpest poster) inside one folder named after the show.

    python remove_duplicates.py                          preview, then ask before changing anything
    python remove_duplicates.py "E:\\path\\to\\data"       any data folder (or its series_download folder)
    python remove_duplicates.py --yes                    no question (for scripts / scheduled tasks)
    python remove_duplicates.py --delete                 delete extra copies instead of moving them

By default extra copies go to data/_duplicates/, so nothing is lost. Delete
that folder yourself once you have checked the result.
"""

import argparse
import os
import sys

from extractor.config import DATA_DIR, DataPaths
from extractor.dedupe import run_dedupe
from extractor.jobs import JobManager


def resolve_data_dir(path: str) -> str:
    """Accept the data folder or its series_download folder."""
    path = os.path.abspath(path)
    if os.path.basename(path).lower() == "series_download":
        return os.path.dirname(path)
    return path


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", nargs="?", default=DATA_DIR, help="data folder (default: ./data)")
    parser.add_argument("--yes", "-y", action="store_true", help="apply without asking")
    parser.add_argument("--dry-run", action="store_true", help="only show what would change")
    parser.add_argument("--delete", action="store_true", help="delete extra copies instead of moving them to _duplicates/")
    args = parser.parse_args()

    data_dir = resolve_data_dir(args.data)
    if not os.path.isdir(os.path.join(data_dir, "series_download")):
        print(f"No series_download folder in: {data_dir}", file=sys.stderr)
        return 1
    print(f"Data folder: {data_dir}\n")

    # 1. Preview
    preview = JobManager(DataPaths(data_dir), echo=True)
    run_dedupe(preview, dry_run=True)
    if preview.total == 0 or args.dry_run:
        return 0

    # 2. Confirm
    where = "DELETED for good" if args.delete else "moved to data/_duplicates/"
    if not args.yes:
        answer = input(f"\nMerge these folders? Extra copies will be {where}. [y/N] ").strip().lower()
        if answer not in ("y", "yes"):
            print("Nothing changed.")
            return 0

    # 3. Apply
    print()
    job = JobManager(DataPaths(data_dir), echo=True)
    run_dedupe(job, delete=args.delete)
    return 0


if __name__ == "__main__":
    sys.exit(main())
