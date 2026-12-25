"""Session 6 live build: one table, three groups of readers, and an answer to "who looked at my record?"

request.md  the paragraph from the director. Read it first
visits.csv  one week of visits. Some lines are wrong
reads.csv   who opened which record, and when

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example. The people do not exist.
"""
from __future__ import annotations

import csv
import hashlib
import hmac
from pathlib import Path

HERE = Path(__file__).parent
CLINICS = {"Mill Lane", "Orchard Road", "Station View", "Harbour Street"}
RULES = {  # who may see which columns, and which rows
    "reception": {"columns": ["visit", "name", "clinic", "status"], "own_clinic": True},
    "finance": {"columns": ["visit", "clinic", "fee"], "own_clinic": False},
    "analyst": {"columns": ["clinic", "wait", "patient", "age"], "own_clinic": False},
}


def read(name: str) -> list[dict]:
    """Given: the lines of a file."""
    with (HERE / name).open() as file:
        return list(csv.DictReader(file))


def sort_out(rows: list[dict]) -> tuple[list[dict], list[tuple[str, str]]]:
    """(good rows, refused). Refused is a list of (visit, reason). Use the first reason that fits:

    "no patient"  the patient is empty
    "clinic"      the clinic is not in CLINICS
    "wait"        the wait is not a whole number from 0 to 600
    """
    good, refused = [], []
    for row in rows:
        reason = ("no patient" if not row["patient"] else "clinic" if row["clinic"] not in CLINICS
                  else "wait" if not (row["wait"].isdigit() and int(row["wait"]) <= 600) else None)
        if reason:
            refused.append((row["visit"], reason))
        else:
            good.append(row)
    return good, refused


def token(patient: str, secret: bytes) -> str:
    """A code instead of the patient number: the first 12 characters of HMAC-SHA256, as hex.

    The same patient gets the same code every week. Without the secret, nobody can calculate it.
    """
    return hmac.new(secret, patient.encode(), hashlib.sha256).hexdigest()[:12]


def hide(row: dict, secret: bytes, year: int = 2027) -> dict:
    """A new row without name and birth date. `patient` becomes its token, and `age` is one of "0-39", "40-64", "65+"."""
    age = year - int(row["born"][:4])
    out = {k: v for k, v in row.items() if k not in ("name", "born")}
    return {**out, "patient": token(row["patient"], secret), "age": "0-39" if age < 40 else "40-64" if age < 65 else "65+"}


def view(rows: list[dict], role: str, clinic: str | None = None) -> list[dict]:
    """What this role may see: only its columns, and only the rows of `clinic` if the rule says own_clinic.

    A role that is not in RULES sees nothing: [].
    """
    rule = RULES.get(role)
    if not rule:
        return []
    return [{c: row[c] for c in rule["columns"]} for row in rows if not rule["own_clinic"] or row["clinic"] == clinic]


def weekly(rows: list[dict], least: int = 5) -> list[dict]:
    """For the health office, from hidden rows: one line for each clinic and age group, sorted.

    {"clinic", "age", "patients", "wait"}: number of different patients, and their average wait in whole minutes (round).
    If a group has fewer than `least` patients, both numbers are None.
    """
    groups = {}
    for row in rows:
        groups.setdefault((row["clinic"], row["age"]), []).append(row)
    out = []
    for (clinic, age), found in sorted(groups.items()):
        patients = len({row["patient"] for row in found})
        wait = round(sum(int(row["wait"]) for row in found) / len(found))
        out.append({"clinic": clinic, "age": age, "patients": patients if patients >= least else None, "wait": wait if patients >= least else None})
    return out


def who_looked(reads: list[dict], patient: str) -> list[tuple[str, str, str]]:
    """Given: the answer for a patient who asks. (time, person, reason), oldest first."""
    return sorted((r["time"], r["person"], r["reason"] or "NO REASON GIVEN") for r in reads if r["patient"] == patient)


if __name__ == "__main__":
    secret = b"only-for-this-drill"  # in real life: from AWS Secrets Manager, never in the code
    good, refused = sort_out(read("visits.csv"))
    print(f"{len(good)} good, {len(refused)} refused: " + ", ".join(f"{v} ({why})" for v, why in refused))
    hidden = [hide(row, secret) for row in good]
    print("\nreception at Station View:", view(good, "reception", "Station View")[0])
    print("finance:                  ", view(good, "finance")[0])
    print("analyst:                  ", view(hidden, "analyst")[0])
    print("a visitor:                ", view(good, "visitor"))
    print(f"\n{'for the health office':<24}{'age':<8}{'patients':>9}{'wait':>6}")
    for line in weekly(hidden):
        print(f"{line['clinic']:<24}{line['age']:<8}{line['patients'] or 'hidden':>9}{line['wait'] if line['wait'] is not None else '':>6}")
    print("\nWho looked at the record of P-0117?")
    for time, person, reason in who_looked(read("reads.csv"), "P-0117"):
        print(f"  {time}  {person:<12}{reason}")
