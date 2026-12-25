"""Session 4 drill: a waiting-room screen that stays right when records fail, arrive twice and arrive late.

events.csv  one morning in four clinics. A visit has up to three events: arrived, called, left
            number grows with each event of a visit: 1, 2, 3

`Stream` below imitates Amazon Kinesis Data Streams in memory. put() answers like PutRecords.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
import hashlib
import math
from pathlib import Path

HERE = Path(__file__).parent


def read() -> list[dict]:
    """Given: the events of the morning, in the order in which they happened."""
    with (HERE / "events.csv").open() as file:
        return [{**line, "number": int(line["number"])} for line in csv.DictReader(file)]


class Stream:
    """Given. Each shard takes only a few records for each call. Every fifth call is stored, but the answer gets lost."""

    def __init__(self, shards: int = 4, limit: int = 8):
        self.shards, self.limit, self.calls = [[] for _ in range(shards)], limit, 0

    def put(self, records: list[dict]) -> dict:
        self.calls += 1
        room, answers = [self.limit] * len(self.shards), []
        for record in records:
            n = shard_for(record["visit"], len(self.shards))
            if room[n]:
                room[n] -= 1
                self.shards[n].append(record)
                answers.append({"ShardId": n})
            else:
                answers.append({"ErrorCode": "ProvisionedThroughputExceededException"})
        if self.calls % 5 == 0:
            raise TimeoutError("no answer")
        return {"FailedRecordCount": sum("ErrorCode" in a for a in answers), "Records": answers}

    def everything(self) -> list[dict]:
        return [record for shard in self.shards for record in shard]


def shard_for(key: str, shards: int) -> int:
    """The shard for a partition key, as Kinesis does it when all shards have the same size.

    The MD5 hash of the key is a number from 0 to 2**128 - 1. Cut that range into `shards` equal parts.
    Hint: int(hashlib.md5(key.encode()).hexdigest(), 16)
    """
    return int(hashlib.md5(key.encode()).hexdigest(), 16) * shards // 2**128


def shards_needed(records_per_second: float, kib_each: float) -> int:
    """One shard takes 1,000 records and 1,024 KiB each second. Whichever limit you reach first decides. At least 1."""
    return max(1, math.ceil(max(records_per_second / 1000, records_per_second * kib_each / 1024)))


def busiest(keys: list[str], shards: int) -> float:
    """The part of all records that goes to the busiest shard. 0.25 is perfect for four shards."""
    counts = [0] * shards
    for key in keys:
        counts[shard_for(key, shards)] += 1
    return max(counts) / len(keys)


def send(records: list[dict], put, tries: int = 10) -> list[dict]:
    """Send all records with put(records). Return the ones that still failed after the last try, or [].

    Send again only what failed: an answer with an ErrorCode, in the same place as its record.
    After a TimeoutError you know nothing, so send all of that call again.
    """
    for _ in range(tries):
        if not records:
            break
        try:
            answers = put(records)["Records"]
        except TimeoutError:
            continue
        records = [r for r, a in zip(records, answers) if "ErrorCode" in a]
    return records


def board(events: list[dict]) -> dict:
    """{clinic: people waiting now}. A visit is waiting if its event with the highest number is "arrived".

    Events can be there twice, and in the wrong order. Leave out clinics where nobody waits.
    """
    last = {}
    for event in events:
        if event["visit"] not in last or event["number"] > last[event["visit"]]["number"]:
            last[event["visit"]] = event
    out = {}
    for event in last.values():
        if event["what"] == "arrived":
            out[event["clinic"]] = out.get(event["clinic"], 0) + 1
    return out


if __name__ == "__main__":
    events = read()
    print(f"{len(events)} events. Busiest of 4 shards:")
    for name in ("clinic", "visit"):
        print(f"  partition key {name:<8}{busiest([e[name] for e in events], 4):>5.0%} of all records")
    stream, lost, once = Stream(), [], Stream()
    for i in range(0, len(events), 25):
        lost += send(events[i:i + 25], stream.put)
        try:
            once.put(events[i:i + 25])
        except TimeoutError:
            pass
    arrived = stream.everything()
    print(f"\nsent once, no check: {len(once.everything())} of {len(events)} events arrive")
    print(f"with your send:      {len(arrived)} arrive, {len(arrived) - len({(e['visit'], e['number']) for e in arrived})} of them twice, {len(lost)} lost\n")
    simple = {}
    for e in arrived:  # what most people write first: one more, one less
        if e["what"] != "left":
            simple[e["clinic"]] = simple.get(e["clinic"], 0) + (1 if e["what"] == "arrived" else -1)
    late = board([e for e in arrived if e["time"] >= "10:30"])
    truth, mine = board(events), board(arrived)
    print(f"{'waiting at 11:00':<18}{'really':>8}{'count + and -':>15}{'your board':>12}{'read from 10:30':>17}")
    for clinic in sorted({e["clinic"] for e in events}):
        print(f"{clinic:<18}{truth.get(clinic, 0):>8}{simple.get(clinic, 0):>15}{mine.get(clinic, 0):>12}{late.get(clinic, 0):>17}")
