"""Session 3 drill: place two tables on four slices, as Amazon Redshift does, and choose the best design.

visits.csv    4,000 visits in ten years, in the order in which they were loaded
patients.csv  600 patients, with the area where they live

A slice is a part of a machine. It works on its own rows. If a join needs a row from another slice, that row has to travel.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
import zlib
from pathlib import Path

HERE = Path(__file__).parent


def read(name: str) -> list[dict]:
    """Given: the lines of a file."""
    with (HERE / name).open() as file:
        return list(csv.DictReader(file))


def slice_for(value: str, slices: int) -> int:
    """Given: the slice for one value. The same value always goes to the same slice."""
    return zlib.crc32(value.encode()) % slices


def place(rows: list[dict], style: str, column: str | None = None, slices: int = 4) -> list[list[dict]]:
    """Share out the rows. The result has one list of rows for each slice.

    "KEY"   use slice_for with the value in `column`
    "EVEN"  first row to slice 0, next row to slice 1, and so on, then start again
    "ALL"   every slice gets every row
    """
    out = [[] for _ in range(slices)]
    for i, row in enumerate(rows):
        if style == "ALL":
            for part in out:
                part.append(row)
        else:
            out[slice_for(row[column], slices) if style == "KEY" else i % slices].append(row)
    return out


def busiest(placed: list[list[dict]]) -> float:
    """The largest slice divided by the average slice. 1.0 is perfect."""
    sizes = [len(part) for part in placed]
    return max(sizes) / (sum(sizes) / len(sizes))


def travel(visits: list[list[dict]], patients: list[list[dict]]) -> int:
    """How many patient rows have to travel, so that each slice can join its own visits.

    A slice needs each of its patients once, however many visits they have. Do not count a patient that is already there.
    """
    total = 0
    for mine, there in zip(visits, patients):
        total += len({v["patient"] for v in mine} - {p["patient"] for p in there})
    return total


def blocks(rows: list[dict], column: str, size: int = 100) -> list[tuple[str, str]]:
    """Cut the rows into blocks of `size`, in the given order. For each block: (smallest, largest) value in `column`."""
    out = []
    for i in range(0, len(rows), size):
        values = [row[column] for row in rows[i:i + size]]
        out.append((min(values), max(values)))
    return out


def to_read(ranges: list[tuple[str, str]], first: str, last: str) -> int:
    """How many blocks may hold a value from `first` to `last`, both included. The others can be skipped."""
    return sum(low <= last and high >= first for low, high in ranges)


if __name__ == "__main__":
    visits, patients = read("visits.csv"), read("patients.csv")
    print(f"{'visits by':<12}{'patients by':<14}{'busiest slice':>14}{'patients travel':>17}{'patient rows kept':>19}")
    for a, b in ((("EVEN", None), ("EVEN", None)), (("KEY", "clinic"), ("KEY", "patient")), (("KEY", "patient"), ("KEY", "patient")), (("EVEN", None), ("ALL", None))):
        v, p = place(visits, *a), place(patients, *b)
        print(f"{a[1] or a[0]:<12}{b[1] or b[0]:<14}{busiest(v):>13.2f}x{travel(v, p):>17}{sum(map(len, p)):>19}")
    print("\nblocks to read for December 2026")
    for name, rows in (("as loaded", visits), ("sorted by day", sorted(visits, key=lambda r: r["day"])), ("sorted by clinic, day", sorted(visits, key=lambda r: (r["clinic"], r["day"])))):
        ranges = blocks(rows, "day")
        print(f"{name:<24}{to_read(ranges, '2026-12-01', '2026-12-31'):>3} of {len(ranges)}")
