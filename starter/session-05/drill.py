"""Session 5 drill: a night job that stops a bad file, tries again when that helps, and can run twice.

files/      what the four clinics sent. Some files are wrong, and two of them were sent again later
nights.csv  what happened, in order: which file was loaded for which day, and how often the service was busy first
truth.csv   the correct visits, to compare with at the end

Fill in the functions. Run the tests as often as you like:
    python3 -m unittest -v
Then print the report:
    python3 drill.py
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).parent
COLUMNS = ["visit", "day", "clinic", "status", "fee"]
STATUS = {"booked", "came", "missed"}


class Busy(Exception):
    """Given: a fault that goes away by itself, such as a service with too many requests."""


def read(name: str) -> list[dict]:
    """Given: the lines of a file."""
    with (HERE / name).open() as file:
        return list(csv.DictReader(file))


def check(rows: list[dict], usual: float) -> list[str]:
    """What is wrong with this file, in this order. An empty list means: load it.

    "missing column: fee"   for each of COLUMNS that is not in the first row. If any is missing, or the file is empty, stop here
    "too few rows: 12"      fewer than half of `usual`. An empty file has 0 rows
    "visit twice: V-7"      for each visit that is there more than once, sorted
    "unknown status: done"  for each status that is not in STATUS, sorted
    """
    raise NotImplementedError


def replace_day(table: list[dict], day: str, rows: list[dict]) -> list[dict]:
    """A new table: all other days as they were, and only `rows` for this day. Running it twice changes nothing."""
    raise NotImplementedError


def retry(task, tries: int = 3):
    """Call task() and return its result. If it is Busy, call it again, `tries` times in all.

    After the last try, let Busy through. Let every other fault through at once: trying again would not help.
    """
    raise NotImplementedError


def night(table: list[dict], day: str, fetch, usual: float) -> tuple[list[dict], str]:
    """One night: fetch the rows (with retry), check them, and replace the day. Return (table, message).

    "loaded 84"              the new table
    "held: <the problems>"   the old table, unchanged. Join the problems with ", "
    "failed: busy"           the old table, unchanged
    """
    raise NotImplementedError


def usual_rows(table: list[dict]) -> float:
    """The average number of rows for each day that is in the table. 0 for an empty table."""
    raise NotImplementedError


def fetcher(name: str, busy: int):
    """Given: a function that is Busy a few times, and then returns the rows."""
    left = [busy]

    def fetch():
        if left[0]:
            left[0] -= 1
            raise Busy(name)
        return read(f"files/{name}")

    return fetch


if __name__ == "__main__":
    table, simple = [], []
    for run in read("nights.csv"):
        table, message = night(table, run["day"], fetcher(run["file"], int(run["busy"])), usual_rows(table))
        print(f"{run['day']}  {run['file']:<18}{message}")
        simple += read(f"files/{run['file']}")  # what most people write first: read the file and add it
    truth = read("truth.csv")
    print(f"\n{'day':<12}{'correct':>16}{'just add it':>16}{'your job':>16}")
    for day in sorted({r["day"] for r in truth}):
        line = f"{day:<12}"
        for rows in (truth, simple, table):
            fees = [int(r.get("fee", 0)) for r in rows if r["day"] == day]
            line += f"{len(fees)} / {sum(fees):,}".rjust(16)
        print(line)
    print("\nsame as the correct visits:", sorted(map(str, table)) == sorted(map(str, truth)))
