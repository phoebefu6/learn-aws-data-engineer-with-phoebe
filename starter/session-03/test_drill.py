import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def v(*patients):
    return [{"visit": str(i), "patient": p, "day": f"2026-01-{i + 1:02d}"} for i, p in enumerate(patients)]


class Placing(unittest.TestCase):
    def test_even_deals_like_cards(self):
        placed = drill.place(v("A", "B", "C", "D", "E"), "EVEN", slices=2)
        self.assertEqual([[r["patient"] for r in part] for part in placed], [["A", "C", "E"], ["B", "D"]])

    def test_key_keeps_the_same_value_together(self):
        placed = drill.place(v("A", "B", "A", "C", "A"), "KEY", "patient", 4)
        self.assertEqual(sum(map(len, placed)), 5)
        for p in "ABC":
            self.assertEqual([i for i, part in enumerate(placed) if any(r["patient"] == p for r in part)], [drill.slice_for(p, 4)])

    def test_all_puts_every_row_everywhere(self):
        placed = drill.place(v("A", "B"), "ALL", slices=3)
        self.assertEqual([len(part) for part in placed], [2, 2, 2])

    def test_busiest_slice(self):
        self.assertAlmostEqual(drill.busiest([v("A"), v("B")]), 1.0)
        self.assertAlmostEqual(drill.busiest([v("A", "A", "A"), v("B"), [], []]), 3.0)


class Reading(unittest.TestCase):
    def test_a_patient_travels_once_to_each_slice(self):
        visits = [v("A", "A", "B"), v("A", "C")]
        self.assertEqual(drill.travel(visits, [v("A"), v("B", "C")]), 2)
        self.assertEqual(drill.travel(visits, [v("A", "B", "C"), v("A", "B", "C")]), 0)

    def test_blocks_keep_smallest_and_largest(self):
        rows = [{"day": d} for d in ("03", "01", "02", "09", "05")]
        self.assertEqual(drill.blocks(rows, "day", 2), [("01", "03"), ("02", "09"), ("05", "05")])

    def test_skip_blocks_outside_the_range(self):
        ranges = [("01", "03"), ("04", "06"), ("07", "09"), ("01", "09")]
        self.assertEqual(drill.to_read(ranges, "04", "05"), 2)
        self.assertEqual(drill.to_read(ranges, "03", "04"), 3)


if __name__ == "__main__":
    unittest.main()
