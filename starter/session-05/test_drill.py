import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def rows(n, day="2027-01-18", start=0, **more):
    return [{"visit": f"V-{start + i}", "day": day, "clinic": "Mill Lane", "status": "came", "fee": "20", **more} for i in range(n)]


class Checking(unittest.TestCase):
    def test_a_good_file_and_a_renamed_column(self):
        self.assertEqual(drill.check(rows(10), 12), [])
        renamed = [{("amount" if k == "fee" else k): v for k, v in row.items()} for row in rows(2)]
        self.assertEqual(drill.check(renamed, 12), ["missing column: fee"])

    def test_too_few_rows(self):
        self.assertEqual(drill.check([], 0), ["too few rows: 0"])
        self.assertEqual(drill.check(rows(4), 10), ["too few rows: 4"])
        self.assertEqual(drill.check(rows(5), 10), [])

    def test_twice_and_unknown(self):
        bad = rows(3) + rows(1) + rows(1, start=9, status="done")
        self.assertEqual(drill.check(bad, 5), ["visit twice: V-0", "unknown status: done"])


class Loading(unittest.TestCase):
    def test_running_twice_changes_nothing(self):
        old = rows(2, "2027-01-17", 100)
        once = drill.replace_day(old, "2027-01-18", rows(3))
        self.assertEqual(len(once), 5)
        self.assertEqual(drill.replace_day(once, "2027-01-18", rows(3)), once)
        self.assertEqual(len(old), 2)

    def test_retry_only_what_goes_away(self):
        calls = []

        def busy_twice():
            calls.append(1)
            if len(calls) < 3:
                raise drill.Busy
            return "ok"

        self.assertEqual(drill.retry(busy_twice), "ok")
        broken = []

        def wrong():
            broken.append(1)
            raise ValueError

        with self.assertRaises(ValueError):
            drill.retry(wrong)
        self.assertEqual(len(broken), 1)

    def test_a_bad_file_leaves_the_table_alone(self):
        table = rows(10, "2027-01-17", 100)
        after, message = drill.night(table, "2027-01-18", lambda: rows(2), 10)
        self.assertEqual((after, message), (table, "held: too few rows: 2"))
        self.assertEqual(drill.night(table, "2027-01-18", lambda: rows(9), 10)[1], "loaded 9")

    def test_always_busy_and_the_usual_number(self):
        def busy():
            raise drill.Busy

        self.assertEqual(drill.night([], "2027-01-18", busy, 0), ([], "failed: busy"))
        self.assertEqual(drill.usual_rows([]), 0)
        self.assertEqual(drill.usual_rows(rows(4) + rows(2, "2027-01-19", 50)), 3)


if __name__ == "__main__":
    unittest.main()
