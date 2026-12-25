"""Session 1 data: the first copy, one day of changes, and the old database in the evening. Constructed, always the same."""
import csv
import random
from pathlib import Path

r = random.Random(20270118)
OUT = Path(__file__).resolve().parent.parent / "starter/session-01"
CLINICS = ["Mill Lane"] * 5 + ["Orchard Road"] * 3 + ["Station View"] * 2 + ["Harbour Street"] * 2
FEES = [20, 35, 35, 50, 80]
FIELDS = ["visit", "patient", "clinic", "status", "fee"]
now, first, changes, special = {}, {}, [], set()
for n in range(1, 1201):
    now[f"V-{n:04d}"] = dict(visit=f"V-{n:04d}", patient=f"P-{r.randint(1, 700):03d}", clinic=r.choice(CLINICS), status=r.choice(["booked", "booked", "came", "missed"]), fee=r.choice(FEES))
seq, minute, nextid = 5000, 60, 1201


def log(op, row):
    global seq
    seq += r.choice([1, 1, 2, 3])
    changes.append(dict(op=op, seq=seq, time=f"{minute // 60:02d}:{minute % 60:02d}", **row))


start = {k: dict(v) for k, v in now.items()}
order = list(start)
copied_until = 0
pairs = [(c, m) for c, m in (("Mill Lane", 200), ("Orchard Road", 420), ("Station View", 600))]
planned = {m: c for c, m in pairs}
lates = []  # (seq that arrives late, seq it must come after)
while minute < 1020:
    # the first copy runs from 01:00 to 03:00 and reads ten visits a minute, as they are at that moment
    while copied_until < len(order) and copied_until <= (minute - 60) * 10:
        key = order[copied_until]; copied_until += 1
        if key in now: first[key] = dict(now[key])
    if minute in planned:
        c = planned.pop(minute)
        free = [k for k, v in now.items() if v["clinic"] == c and k not in special and k in first]
        a, b = r.sample(free, 2); special |= {a, b}
        now[a] = dict(now[a], status="missed"); log("U", now[a]); late = seq
        log("D", now.pop(a)); lates.append((late, seq))            # the update arrives after the delete
        gone = now.pop(b); log("D", gone); late = seq
        now[b] = dict(gone, status="booked"); log("I", now[b]); lates.append((late, seq))  # deleted by mistake, and put back
    if r.random() < (0.12 if minute < 420 else 0.55):
        kind = r.random()
        if kind < 0.27:
            row = dict(visit=f"V-{nextid:04d}", patient=f"P-{r.randint(1, 700):03d}", clinic=r.choice(CLINICS), status="booked", fee=r.choice(FEES)); nextid += 1
            now[row["visit"]] = row; log("I", row)
            if r.random() < 0.2:
                now[row["visit"]] = dict(row, status="came", fee=r.choice(FEES)); special.add(row["visit"]); late = seq; log("U", now[row["visit"]]); lates.append((late, seq))
        else:
            free = [k for k in now if k not in special]
            key = r.choice(free)
            if kind < 0.37: special.add(key); log("D", now.pop(key))
            else:
                now[key] = dict(now[key], status=r.choice(["came", "came", "missed", "booked"]), fee=r.choice(FEES)); log("U", now[key])
                if r.random() < 0.22:
                    late = seq; now[key] = dict(now[key], status="came", fee=r.choice(FEES)); log("U", now[key]); special.add(key)
                    lates.append((late, seq))
    minute += 1
by = {c["seq"]: c for c in changes}
after = {}
for late, then in lates:
    if r.random() < 0.55 or by[late]["op"] == "D" or by[then]["op"] == "D": after.setdefault(then, []).append(late)
moved = {x for v in after.values() for x in v}
arrival = []
for c in changes:
    if c["seq"] in moved: continue
    arrival.append(c)
    arrival += [by[x] for x in after.get(c["seq"], [])]
# the task stopped and started again: 40 changes arrive a second time
again = 260
arrival[again:again] = arrival[again - 40:again]
with (OUT / "first_copy.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(first.values())
with (OUT / "changes.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, ["op", "seq", "time", *FIELDS]); w.writeheader(); w.writerows(arrival)
with (OUT / "old_database.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(now[k] for k in sorted(now))
print(len(first), "copied,", len(changes), "changes,", len(arrival), "lines,", len(now), "in the evening,", len(moved), "late")
