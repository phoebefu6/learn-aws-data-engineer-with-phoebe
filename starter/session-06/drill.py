"""Session 6 live build: one table, three groups of readers, and an answer to "who looked at my record?"

request.md  the paragraph from the director. Read it first
visits.csv  one week of visits. Some lines are wrong
reads.csv   who opened which record, and when

Fill in the functions. Run the tests as often as you like:
    python3 -m unittest -v
Then print the report:
    python3 drill.py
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
    raise NotImplementedError


def token(patient: str, secret: bytes) -> str:
    """A code instead of the patient number: the first 12 characters of HMAC-SHA256, as hex.

    The same patient gets the same code every week. Without the secret, nobody can calculate it.
    """
    raise NotImplementedError


def hide(row: dict, secret: bytes, year: int = 2027) -> dict:
    """A new row without name and birth date. `patient` becomes its token, and `age` is one of "0-39", "40-64", "65+"."""
    raise NotImplementedError


def view(rows: list[dict], role: str, clinic: str | None = None) -> list[dict]:
    """What this role may see: only its columns, and only the rows of `clinic` if the rule says own_clinic.

    A role that is not in RULES sees nothing: [].
    """
    raise NotImplementedError


def weekly(rows: list[dict], least: int = 5) -> list[dict]:
    """For the health office, from hidden rows: one line for each clinic and age group, sorted.

    {"clinic", "age", "patients", "wait"}: number of different patients, and their average wait in whole minutes (round).
    If a group has fewer than `least` patients, both numbers are None.
    """
    raise NotImplementedError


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
