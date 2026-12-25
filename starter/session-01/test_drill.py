import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def row(visit, status="booked", fee=20, clinic="Mill Lane"):
    return {"visit": visit, "patient": "P-001", "clinic": clinic, "status": status, "fee": fee}


def change(op, seq, visit, **more):
    return {"op": op, "seq": seq, "time": "09:00", **row(visit, **more)}


def after(*changes):
    copy = drill.start([row("V-1"), row("V-2")])
    used = [drill.apply(copy, c) for c in changes]
    return drill.current(copy), used


class Applying(unittest.TestCase):
    def test_insert_update_and_delete(self):
        rows, used = after(change("I", 11, "V-0"), change("U", 12, "V-1", status="came"), change("D", 13, "V-2"))
        self.assertEqual(rows, [row("V-0"), row("V-1", status="came")])
        self.assertEqual(used, [True, True, True])

    def test_the_same_change_twice(self):
        rows, used = after(change("U", 11, "V-1", fee=50), change("U", 12, "V-1", fee=80), change("U", 11, "V-1", fee=50), change("U", 12, "V-1", fee=80))
        self.assertEqual(rows[0]["fee"], 80)
        self.assertEqual(used, [True, True, False, False])

    def test_a_late_update_does_not_win(self):
        rows, used = after(change("U", 15, "V-1", status="came"), change("U", 11, "V-1", status="missed"))
        self.assertEqual(rows[0]["status"], "came")
        self.assertEqual(used, [True, False])

    def test_a_deleted_visit_does_not_come_back(self):
        rows, used = after(change("D", 15, "V-1"), change("U", 11, "V-1"), change("D", 20, "V-9"), change("I", 19, "V-9"))
        self.assertEqual([r["visit"] for r in rows], ["V-2"])
        self.assertEqual(used, [True, False, True, False])

    def test_deleted_by_mistake_and_put_back(self):
        rows, _ = after(change("I", 16, "V-1", status="came"), change("D", 15, "V-1"))
        self.assertEqual(rows, [row("V-1", status="came"), row("V-2")])


class Proving(unittest.TestCase):
    def test_totals_for_each_clinic(self):
        rows = [row("V-1", fee=20), row("V-2", fee=35), row("V-3", fee=80, clinic="Station View")]
        self.assertEqual(drill.totals(rows), {"Mill Lane": (2, 55), "Station View": (1, 80)})

    def test_compare_row_by_row(self):
        old = [row("V-1"), row("V-2"), row("V-4")]
        new = [row("V-3"), row("V-2", fee=50), row("V-1")]
        self.assertEqual(drill.compare(old, new), {"missing": ["V-4"], "extra": ["V-3"], "different": ["V-2"]})


if __name__ == "__main__":
    unittest.main()
