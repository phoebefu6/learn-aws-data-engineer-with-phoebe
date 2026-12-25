"""Data for the drills of sessions 2 to 6, and drill.py for each: solution.py without the answers. Always the same."""
import ast
import csv
import datetime as dt
import random
from pathlib import Path

START = Path(__file__).resolve().parent.parent / "starter"
CL = ["Mill Lane"] * 5 + ["Orchard Road"] * 3 + ["Station View"] * 2 + ["Harbour Street"] * 2
DRILL = "Fill in the functions. Run the tests as often as you like:\n    python3 -m unittest -v\nThen print the report:\n    python3 drill.py"
DONE = "One worked answer. Try drill.py first. To run the tests against this file:\n    DRILL=solution python3 -m unittest -v"


def write(path, rows, fields=None):
    path = START / path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fields or list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def two():
    r = random.Random(2)
    areas = ["Mill Lane side", "Old Town", "Harbour", "Station quarter", "Outside the city"]
    people = [{"patient": "P-0000", "area": "no address"}, {"patient": "P-0001", "area": "Elm House care home"}] + [{"patient": f"P-{i:04d}", "area": r.choice(areas)} for i in range(2, 1200)]
    keys = ["P-0000"] * 2100 + ["P-0001"] * 720 + [r.choice(people[2:])["patient"] for _ in range(3180)]
    r.shuffle(keys)
    write("session-02/visits.csv", [{"visit": f"V-{i:05d}", "patient": k, "clinic": r.choice(CL), "fee": r.choice([20, 35, 35, 50, 80])} for i, k in enumerate(keys, 1)])
    write("session-02/patients.csv", people)


def three():
    r = random.Random(3)
    people = [{"patient": f"P-{i:04d}", "area": r.choice(["Old Town", "Harbour", "Station quarter", "Outside the city"])} for i in range(1, 601)]
    first = dt.date(2017, 1, 1)
    write("session-03/visits.csv", [{"visit": f"V-{i:05d}", "day": first + dt.timedelta(r.randrange(3652)), "patient": r.choice(people)["patient"], "clinic": r.choice(CL), "fee": r.choice([20, 35, 50, 80])} for i in range(1, 4001)])
    write("session-03/patients.csv", people)


def four():
    r = random.Random(4)
    out = []
    for i in range(1, 171):
        clinic, t = r.choice(CL), r.randrange(480, 658)
        for n, what in enumerate(("arrived", "called", "left"), 1):
            if t < 660:
                out.append({"time": f"{t // 60:02d}:{t % 60:02d}", "clinic": clinic, "visit": f"V-{i:03d}", "number": n, "what": what})
            t += r.randrange(8, 75) if n == 1 else r.randrange(5, 25)
    write("session-04/events.csv", sorted(out, key=lambda e: (e["time"], e["visit"], e["number"])))


def five():
    r = random.Random(5)
    fields, truth, vid = ["visit", "day", "clinic", "status", "fee"], [], 7000
    days = {}
    for d in range(18, 23):
        rows = []
        for _ in range(r.randrange(76, 95)):
            vid += 1
            rows.append({"visit": f"V-{vid}", "day": f"2027-01-{d}", "clinic": r.choice(CL), "status": r.choice(["booked", "came", "came", "missed"]), "fee": r.choice([20, 35, 50, 80])})
        days[d] = rows
        truth += rows
        write(f"session-05/files/jan-{d}.csv", rows)
    write("session-05/files/jan-20.csv", [{("amount" if k == "fee" else k): v for k, v in row.items()} for row in days[20]])
    write("session-05/files/jan-20-again.csv", days[20])
    write("session-05/files/jan-21.csv", days[21][:31])
    write("session-05/files/jan-21-again.csv", days[21])
    write("session-05/truth.csv", truth, fields)
    write("session-05/nights.csv", [dict(day=f"2027-01-{d}", file=f"jan-{f}.csv", busy=b) for d, f, b in ((18, "18", 0), (19, "19", 2), (20, "20", 0), (20, "20-again", 0), (21, "21", 0), (21, "21-again", 1), (22, "22", 0), (22, "22", 0))])


def six():
    r = random.Random(6)
    first = ["Ada", "Ben", "Cleo", "Dina", "Emil", "Fay", "Gus", "Hana", "Ivo", "June", "Karl", "Lena"]
    last = ["Alder", "Birch", "Cedar", "Dogwood", "Elder", "Fir", "Gorse", "Hazel", "Ivy", "Juniper"]
    people = [{"patient": f"P-{i:04d}", "name": f"{r.choice(first)} {r.choice(last)}", "born": f"{r.randrange(1935, 2015)}-{r.randrange(1, 13):02d}-{r.randrange(1, 29):02d}", "clinic": r.choice(CL)} for i in range(100, 250)]
    rows = []
    for i in range(1, 181):
        p = r.choice(people)
        old = 2027 - int(p["born"][:4]) >= 65
        rows.append({"visit": f"V-{i:03d}", **p, "status": r.choice(["came", "came", "missed"]), "wait": r.randrange(5, 40) + (r.randrange(5, 25) if old else 0), "fee": r.choice([20, 35, 50, 80])})
    rows[16]["patient"] = ""
    rows[40]["clinic"] = "Station Veiw"
    rows[77]["wait"] = -4
    rows[101]["wait"] = 1440
    write("session-06/visits.csv", rows)
    staff = [("m.okafor", "appointment"), ("s.lind", "appointment"), ("t.reyes", "bill"), ("j.brandt", "")]
    reads = [{"time": f"2027-01-{r.randrange(18, 23)} {r.randrange(8, 17):02d}:{r.randrange(60):02d}", "person": s, "patient": r.choice(people)["patient"], "reason": why} for s, why in (r.choice(staff) for _ in range(60)) ]
    reads += [dict(time=t, person=s, patient="P-0117", reason=w) for t, s, w in (("2027-01-19 09:12", "m.okafor", "appointment"), ("2027-01-21 15:40", "t.reyes", "bill"), ("2027-01-21 22:47", "j.brandt", ""))]
    write("session-06/reads.csv", sorted(reads, key=lambda x: x["time"]))


def strip(n):
    folder = START / f"session-{n:02d}"
    src = (folder / "solution.py").read_text().replace(DONE, "@@HOW@@")
    lines = src.splitlines()
    for f in reversed([x for x in ast.parse(src).body if isinstance(x, ast.FunctionDef)]):
        if not ast.get_docstring(f).startswith("Given"):
            lines[f.body[0].end_lineno:f.end_lineno] = ["    raise NotImplementedError"]
    (folder / "drill.py").write_text("\n".join(lines).replace("@@HOW@@", DRILL) + "\n")
    (folder / "solution.py").write_text(src.replace("@@HOW@@", DONE))


for make in (two, three, four, five, six):
    make()
for n in range(2, 7):
    strip(n)
