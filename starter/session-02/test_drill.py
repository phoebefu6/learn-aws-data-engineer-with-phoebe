import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def visits(**count):
    return [{"visit": f"{k}{i}", "patient": k, "key": k, "fee": "20"} for k, n in count.items() for i in range(n)]


PATIENTS = [{"patient": k, "key": k, "area": a} for k, a in (("A", "North"), ("B", "South"), ("C", "East"))]


class Finding(unittest.TestCase):
    def test_share_counts_every_worker(self):
        sizes = drill.share(visits(A=5, B=1), 8)
        self.assertEqual(len(sizes), 8)
        self.assertEqual(sum(sizes), 6)
        self.assertGreaterEqual(sizes[drill.worker_for("A", 8)], 5)

    def test_the_busiest_worker_sets_the_time(self):
        minutes, dollars = drill.clock([600, 0, 100])
        self.assertAlmostEqual(minutes, 60)
        self.assertAlmostEqual(dollars, 1.32)

    def test_heavy_means_more_than_a_fair_share(self):
        rows = visits(A=6, B=2, C=2)
        self.assertEqual(drill.heavy(rows, 2), ["A"])
        self.assertEqual(drill.heavy(rows, 5), ["A"])
        self.assertEqual(drill.heavy(rows, 6), ["A", "B", "C"])


class Splitting(unittest.TestCase):
    def test_only_the_heavy_key_is_split(self):
        rows = drill.split(visits(A=6, B=2), ["A"], 3)
        self.assertEqual([r["key"] for r in rows], ["A#0", "A#1", "A#2", "A#0", "A#1", "A#2", "B", "B"])
        self.assertEqual({r["patient"] for r in rows}, {"A", "B"})

    def test_the_input_is_not_changed(self):
        rows = visits(A=4)
        drill.split(rows, ["A"], 2)
        self.assertEqual({r["key"] for r in rows}, {"A"})

    def test_the_other_side_gets_copies(self):
        rows = drill.copies(PATIENTS, ["A"], 3)
        self.assertEqual([r["key"] for r in rows], ["A#0", "A#1", "A#2", "B", "C"])
        self.assertEqual([r["area"] for r in rows[:3]], ["North"] * 3)

    def test_the_report_stays_the_same(self):
        rows = visits(A=9, B=2, C=1)
        before = drill.by_area(drill.join(rows, PATIENTS))
        after = drill.by_area(drill.join(drill.split(rows, ["A"], 4), drill.copies(PATIENTS, ["A"], 4)))
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
