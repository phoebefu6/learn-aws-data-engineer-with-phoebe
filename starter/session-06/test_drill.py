import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def row(visit="V-1", patient="P-1", **more):
    return {"visit": visit, "patient": patient, "name": "Ada Example", "born": "1950-03-02", "clinic": "Mill Lane", "status": "came", "wait": "20", "fee": "35", **more}


class Sorting(unittest.TestCase):
    def test_refused_rows_have_a_reason(self):
        rows = [row(), row("V-2", ""), row("V-3", clinic="Mill Ln"), row("V-4", wait="-5"), row("V-5", wait="900"), row("V-6", "", wait="x")]
        good, refused = drill.sort_out(rows)
        self.assertEqual(good, [row()])
        self.assertEqual(refused, [("V-2", "no patient"), ("V-3", "clinic"), ("V-4", "wait"), ("V-5", "wait"), ("V-6", "no patient")])


class Hiding(unittest.TestCase):
    def test_token_needs_the_secret(self):
        self.assertEqual(drill.token("P-1", b"a"), drill.token("P-1", b"a"))
        self.assertNotEqual(drill.token("P-1", b"a"), drill.token("P-1", b"b"))
        self.assertEqual(len(drill.token("P-1", b"a")), 12)

    def test_no_name_and_no_birth_date(self):
        hidden = drill.hide(row(), b"a")
        self.assertFalse({"name", "born"} & hidden.keys())
        self.assertNotIn("P-1", hidden.values())
        self.assertEqual([drill.hide(row(born=f"{y}-01-01"), b"a")["age"] for y in (1988, 1987, 1963, 1962)], ["0-39", "40-64", "40-64", "65+"])


class Showing(unittest.TestCase):
    def test_reception_sees_only_its_clinic(self):
        rows = [row(), row("V-2", clinic="Station View")]
        self.assertEqual(drill.view(rows, "reception", "Station View"), [{"visit": "V-2", "name": "Ada Example", "clinic": "Station View", "status": "came"}])

    def test_finance_sees_fees_and_strangers_nothing(self):
        self.assertEqual(drill.view([row()], "finance"), [{"visit": "V-1", "clinic": "Mill Lane", "fee": "35"}])
        self.assertEqual(drill.view([row()], "visitor"), [])

    def test_weekly_counts_patients_not_visits(self):
        rows = [{"clinic": "Mill Lane", "age": "65+", "patient": p, "wait": w} for p, w in (("a", "10"), ("a", "20"), ("b", "40"))]
        self.assertEqual(drill.weekly(rows, 2), [{"clinic": "Mill Lane", "age": "65+", "patients": 2, "wait": 23}])

    def test_small_groups_are_hidden(self):
        rows = [{"clinic": "Mill Lane", "age": "65+", "patient": "a", "wait": "10"}] * 9
        self.assertEqual(drill.weekly(rows), [{"clinic": "Mill Lane", "age": "65+", "patients": None, "wait": None}])


if __name__ == "__main__":
    unittest.main()
