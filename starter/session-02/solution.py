"""Session 2 drill: find the group that blocks the night job, split it, and prove that the report did not change.

visits.csv    6,000 lines. Each line stands for 10,000 visits, so this is a job with 60 million rows
patients.csv  one line for each patient, with the area where they live

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
import zlib
from pathlib import Path

HERE = Path(__file__).parent
MINUTES_PER_LINE = 0.1  # what one worker needs for one line. Invented, like the rest of the data
PRICE = 0.44            # dollars for one worker for one hour (AWS Glue, one DPU, US East, read in December 2026)


def read(name: str) -> list[dict]:
    """Given: the lines of a file. Each line gets a `key`. Rows with the same key go to the same worker."""
    with (HERE / name).open() as file:
        return [{**line, "key": line["patient"]} for line in csv.DictReader(file)]


def worker_for(key: str, workers: int) -> int:
    """Given: which worker gets this key. Spark uses another formula, but the idea is the same."""
    return zlib.crc32(key.encode()) % workers


def join(visits: list[dict], patients: list[dict]) -> list[dict]:
    """Given: add the area to each visit. A visit without a matching key keeps its place, with area None."""
    area = {p["key"]: p["area"] for p in patients}
    return [{**v, "area": area.get(v["key"])} for v in visits]


def share(rows: list[dict], workers: int) -> list[int]:
    """How many rows each worker gets: a list with one number for each worker, also when it is 0."""
    sizes = [0] * workers
    for row in rows:
        sizes[worker_for(row["key"], workers)] += 1
    return sizes


def clock(sizes: list[int]) -> tuple[float, float]:
    """(minutes, dollars) for the job. It ends when the busiest worker ends, and you pay for all of them until then."""
    minutes = max(sizes) * MINUTES_PER_LINE
    return minutes, len(sizes) * minutes / 60 * PRICE


def heavy(rows: list[dict], workers: int) -> list[str]:
    """The keys that alone have more rows than one fair share (all rows / workers), sorted."""
    count = {}
    for row in rows:
        count[row["key"]] = count.get(row["key"], 0) + 1
    return sorted(key for key, n in count.items() if n > len(rows) / workers)


def split(visits: list[dict], keys: list[str], pieces: int) -> list[dict]:
    """New rows, in which each heavy key is dealt out over `pieces` new keys: P-0000#0, P-0000#1, and so on.

    Give the first row #0, the next one #1, and start again after the last piece. Leave the other rows as they are.
    """
    out = []
    for i, visit in enumerate(visits):
        out.append({**visit, "key": f"{visit['key']}#{i % pieces}"} if visit["key"] in keys else visit)
    return out


def copies(patients: list[dict], keys: list[str], pieces: int) -> list[dict]:
    """The other side of the join. The row of a heavy key is needed once for each piece. Others stay single."""
    out = []
    for patient in patients:
        out += [{**patient, "key": f"{patient['key']}#{n}"} for n in range(pieces)] if patient["key"] in keys else [patient]
    return out


def by_area(rows: list[dict]) -> dict:
    """Given: the report. {area: (visits, fees)}"""
    out = {}
    for row in rows:
        n, fees = out.get(row["area"], (0, 0))
        out[row["area"]] = (n + 1, fees + int(row["fee"]))
    return out


if __name__ == "__main__":
    visits, patients = read("visits.csv"), read("patients.csv")
    keys = heavy(visits, 10)
    print("rows for each of 10 workers:", share(visits, 10))
    print("too heavy:", ", ".join(f"{k} ({sum(v['key'] == k for v in visits)} rows)" for k in keys), "\n")
    print(f"{'':<34}{'busiest':>8}{'minutes':>9}{'dollars':>9}")
    plans = [("10 workers, as it is", visits, 10), ("20 workers, as it is", visits, 20), ("40 workers, as it is", visits, 40),
             ("10 workers, heavy in 10 pieces", split(visits, keys, 10), 10), ("10 workers, heavy in 50 pieces", split(visits, keys, 50), 10),
             ("20 workers, heavy in 100 pieces", split(visits, keys, 100), 20)]
    for name, rows, workers in plans:
        sizes = share(rows, workers)
        print(f"{name:<34}{max(sizes):>8}{clock(sizes)[0]:>9.0f}{clock(sizes)[1]:>9.2f}")
    before = by_area(join(visits, patients))
    after = by_area(join(split(visits, keys, 50), copies(patients, keys, 50)))
    forgot = by_area(join(split(visits, keys, 50), patients))
    print("\nsame report after the split:", before == after)
    print("if you forget the copies:   ", forgot.get(None, (0, 0))[0], "rows lose their area")
