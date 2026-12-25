import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def event(visit, number, clinic="Mill Lane"):
    return {"time": "09:00", "clinic": clinic, "visit": visit, "number": number, "what": ("arrived", "called", "left")[number - 1]}


class Planning(unittest.TestCase):
    def test_shard_like_kinesis(self):
        # the MD5 of "a" starts with 0, and the MD5 of "hello" with 5
        self.assertEqual([drill.shard_for(k, 4) for k in ("a", "hello")], [0, 1])
        self.assertEqual({drill.shard_for(str(i), 3) for i in range(50)}, {0, 1, 2})

    def test_shards_needed(self):
        self.assertEqual(drill.shards_needed(3, 1), 1)
        self.assertEqual(drill.shards_needed(2500, 0.1), 3)
        self.assertEqual(drill.shards_needed(500, 10), 5)

    def test_one_key_goes_to_one_shard(self):
        self.assertEqual(drill.busiest(["Mill Lane"] * 9, 4), 1.0)
        self.assertLess(drill.busiest([f"V-{i}" for i in range(1000)], 4), 0.32)


class Sending(unittest.TestCase):
    def test_send_again_only_what_failed(self):
        calls = []

        def put(records):
            calls.append(list(records))
            return {"Records": [{"ErrorCode": "x"} if r == "b" and len(calls) < 3 else {"ShardId": 0} for r in records]}

        self.assertEqual(drill.send(["a", "b", "c"], put), [])
        self.assertEqual(calls, [["a", "b", "c"], ["b"], ["b"]])

    def test_no_answer_means_send_all_and_give_up_in_the_end(self):
        calls = []

        def put(records):
            calls.append(list(records))
            raise TimeoutError

        self.assertEqual(drill.send(["a", "b"], put, tries=3), ["a", "b"])
        self.assertEqual(calls, [["a", "b"]] * 3)


class Reading(unittest.TestCase):
    def test_twice_and_out_of_order(self):
        events = [event("V-1", 2), event("V-1", 1), event("V-2", 1), event("V-2", 1), event("V-3", 1), event("V-3", 3)]
        self.assertEqual(drill.board(events), {"Mill Lane": 1})

    def test_each_clinic_and_no_zeros(self):
        events = [event("V-1", 1), event("V-2", 1, "Station View"), event("V-3", 1), event("V-4", 1, "Orchard Road"), event("V-4", 2, "Orchard Road")]
        self.assertEqual(drill.board(events), {"Mill Lane": 2, "Station View": 1})


if __name__ == "__main__":
    unittest.main()
