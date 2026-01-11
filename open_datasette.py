#!/usr/bin/env -S pipx run
# /// script
# requires-python = ">=3.13"
# dependencies = [
#   "datasette ~= 1.0a23",
#   "datasette-plot ~= 0.1",
#   "requests ~= 2.32",
#   "rich ~= 14.1",
#   "sqlite-utils ~= 3.39",
# ]
# ///
"""Script to pull latest CSV into a SQLite database and open with Datasette."""

import csv
import subprocess
import sys
import time
import webbrowser
from argparse import ArgumentParser
from datetime import datetime
from io import StringIO
from pathlib import Path

import requests
import rich.status
from sqlite_utils import Database

app_path = Path(__file__).parent / "datasette_app"
db_path = Path(__file__).parent / "datasette_app" / "data.db"

col_types = {
    "pin": str,
    "raw_value": int,
    "scaled_value": float,
    "year": int,
    "month": int,
    "mday": int,
    "hour": int,
    "minute": int,
    "second": int,
}


def main():
    options = get_options()
    _db = fresh_db(options)
    webbrowser.open("http://localhost:8001/" + options.view.lstrip("/"))
    subprocess.run(
        [
            sys.executable,
            "-m",
            "datasette",
            str(app_path),
            "--setting",
            "max_returned_rows",
            "2000",
        ]
    )


def get_options():
    parser = ArgumentParser()
    parser.add_argument(
        "url",
        help="URL or IP address on which `main.py` is running (make sure to include port)",
    )
    parser.add_argument(
        "--cache-lifetime",
        help="Retrieve the latest measurements if cache is older than this many seconds",
        type=int,
        default=600,
    )
    parser.add_argument(
        "--cutoff-year",
        help="Exclude records from before this year from the database (typically measurements with inaccurate timestamps due to NTP issues)",
        type=int,
        default=2024,
    )
    parser.add_argument(
        "--view",
        help="Path to open in web browser",
        type=str,
        default="/recent/",
    )

    return parser.parse_args()


def is_db_stale(options):
    try:
        cache_age = time.time() - db_path.stat().st_mtime
        return cache_age > options.cache_lifetime
    except FileNotFoundError:
        return True


def get_csv(options):
    csv_url = options.url.rstrip("/") + "/data"
    with rich.status.Status(f"Fetching {csv_url}"):
        resp = requests.get(csv_url)
    return resp.content.decode()


def csv_to_db(options, csv_str):
    def rows():
        for row in csv.DictReader(StringIO(csv_str)):
            typed = {key: col_types[key](value) for key, value in row.items()}

            # Filter
            if typed["year"] < options.cutoff_year:
                continue

            # Add ISO datetime column
            typed["datetime"] = datetime(
                year=typed["year"],
                month=typed["month"],
                day=typed["mday"],
                hour=typed["hour"],
                minute=typed["minute"],
                second=typed["second"],
            ).isoformat()

            yield typed

    with rich.status.Status(f"Populating {db_path}"):
        db = Database(db_path, recreate=True, strict=True)
        db["data"].insert_all(rows())

    return db


def fresh_db(options):
    if is_db_stale(options):
        csv_data = get_csv(options)
        return csv_to_db(options, csv_data)

    return Database(db_path, recreate=False)


if __name__ == "__main__":
    main()
