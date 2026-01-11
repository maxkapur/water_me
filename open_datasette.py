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

# TODO: Add a direct link to this URL

# http://localhost:8001/data/-/query?sql=select%0D%0A++rowid%2C%0D%0A++pin%2C%0D%0A++raw_value%2C%0D%0A++scaled_value%2C%0D%0A++year%2C%0D%0A++month%2C%0D%0A++mday%2C%0D%0A++hour%2C%0D%0A++minute%2C%0D%0A++second%2C%0D%0A++datetime%0D%0Afrom%0D%0A++data%0D%0Awhere%0D%0A++datetime+%3E%3D+DATE%28%27now%27%2C+%27-14+days%27%29%3B&_plot-mark=%7B%22mark%22%3A%22line-y%22%2C%22options%22%3A%7B%22x%22%3A%22datetime%22%2C%22y%22%3A%22scaled_value%22%2C%22tip%22%3Atrue%7D%7D


def main():
    options = get_options()
    _db = fresh_db(options)
    webbrowser.open("http://localhost:8001")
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
