"""Writes the three practice files in files/. All of it is invented, and always the same."""
import csv
import random
from pathlib import Path

r, out, n = random.Random(8), Path(__file__).parent / "files", 8000
out.mkdir(exist_ok=True)


def write(name, rows):
    with (out / name).open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


for day, count in ((19, 88), (20, 91)):
    rows = []
    for _ in range(count):
        n += 1
        rows.append({"visit": f"V-{n}", "day": f"2027-01-{day}", "patient": f"P-{r.randrange(1, 60):04d}", "clinic": r.choice(["Mill Lane", "Orchard Road", "Station View", "Harbour Street"]),
                     "status": r.choice(["came", "came", "missed"]), "fee": r.choice([20, 35, 50, 80])})
    if day == 19:
        write("jan-19.csv", rows)
    else:
        write("jan-20-again.csv", rows)
        write("jan-20.csv", [{("amount" if k == "fee" else k): v for k, v in row.items()} for row in rows])
