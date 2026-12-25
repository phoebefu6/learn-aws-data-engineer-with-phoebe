"""Session 1 drill: apply one day of changes to a copy of the visits.

first_copy.csv    the visits as they were read between 01:00 and 03:00. The clinics were already working
changes.csv       every change of the day, in the order it arrived. op is I (insert), U (update) or D (delete)
old_database.csv  the old database in the evening. Your copy has to look like this

Every change has a number, seq, that grows in the order in which things really happened. Some changes arrive late,
and 40 arrive twice. The visits are constructed.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).parent
FIELDS = ["visit", "patient", "clinic", "status", "fee"]


def read(name: str) -> list[dict]:
    """Given: the rows of a file, with whole numbers for fee and seq."""
    with (HERE / name).open() as file:
        return [{k: int(v) if k in ("fee", "seq") else v for k, v in row.items()} for row in csv.DictReader(file)]


def start(rows: list[dict]) -> dict:
    """Turn the first copy into {visit: {"row": the five fields, "seq": 0}}.

    seq is the number of the last change that you applied to this visit. 0 means: none yet.
    """
    return {row["visit"]: {"row": {f: row[f] for f in FIELDS}, "seq": 0} for row in rows}


def apply(copy: dict, change: dict) -> bool:
    """Apply one change to `copy`. Return True if you used it, and False if you ignored it.

    Ignore a change if this visit already has the same number, or a higher one. After a delete, keep the number
    and set "row" to None. Without it, you cannot know that a late update is too old.
    """
    seen = copy.get(change["visit"])
    if seen and change["seq"] <= seen["seq"]:
        return False
    row = None if change["op"] == "D" else {f: change[f] for f in FIELDS}
    copy[change["visit"]] = {"row": row, "seq": change["seq"]}
    return True


def current(copy: dict) -> list[dict]:
    """The rows that a report may see: no deleted visits, sorted by visit."""
    return [copy[visit]["row"] for visit in sorted(copy) if copy[visit]["row"]]


def totals(rows: list[dict]) -> dict:
    """{clinic: (number of visits, sum of the fees)}."""
    found = {}
    for row in rows:
        visits, fees = found.get(row["clinic"], (0, 0))
        found[row["clinic"]] = (visits + 1, fees + row["fee"])
    return found


def compare(old: list[dict], new: list[dict]) -> dict:
    """Compare row by row: {"missing": [...], "extra": [...], "different": [...]}, each a sorted list of visits.

    missing: only in old. extra: only in new. different: in both, but a field is not the same.
    """
    a, b = {row["visit"]: row for row in old}, {row["visit"]: row for row in new}
    return {"missing": sorted(a.keys() - b.keys()), "extra": sorted(b.keys() - a.keys()),
            "different": sorted(visit for visit in a.keys() & b.keys() if a[visit] != b[visit])}


if __name__ == "__main__":
    first, changes, old = read("first_copy.csv"), read("changes.csv"), read("old_database.csv")
    simple = {row["visit"]: row for row in first}
    for change in changes:  # what most people write first: do what the line says, in the order of the file
        if change["op"] == "D":
            simple.pop(change["visit"], None)
        else:
            simple[change["visit"]] = {f: change[f] for f in FIELDS}
    copy = start(first)
    used = sum(apply(copy, change) for change in changes)
    print(f"{len(changes)} changes arrived, {used} used, {len(changes) - used} ignored\n")
    print(f"{'':<24}{'visits':>7}{'missing':>9}{'extra':>7}{'different':>11}")
    print(f"{'old database':<24}{len(old):>7}")
    for name, rows in (("first copy only", first), ("in the order of arrival", list(simple.values())), ("with your rule", current(copy))):
        found = compare(old, rows)
        print(f"{name:<24}{len(rows):>7}{len(found['missing']):>9}{len(found['extra']):>7}{len(found['different']):>11}")
    print(f"\n{'visits and fees':<18}{'old database':>16}{'order of arrival':>20}{'your rule':>16}")
    a, b, c = totals(old), totals(list(simple.values())), totals(current(copy))
    for clinic in sorted(a):
        print(f"{clinic:<18}" + "".join(f"{f'{t[clinic][0]} / {t[clinic][1]:,}':>{w}}" for t, w in ((a, 16), (b, 20), (c, 16))))
