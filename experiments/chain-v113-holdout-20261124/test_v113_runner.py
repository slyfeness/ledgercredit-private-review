import unittest
from v113_runner import same_answer, prefix_delta


class V113Tests(unittest.TestCase):
    def test_compare_only_answer_and_treat_two_missing_as_agreement(self):
        self.assertTrue(same_answer(None,None))
        self.assertFalse(same_answer(None,"Ada Lovelace"))
        self.assertTrue(same_answer("The Ada Lovelace (writer)","Ada Lovelace"))
        self.assertFalse(same_answer("Ada Lovelace","Grace Hopper"))

    def test_cache_ratio_uses_per_replica_token_counter_deltas(self):
        first=[{"hits":10,"queries":25},{"hits":0,"queries":0}]
        last=[{"hits":30,"queries":65},{"hits":9,"queries":10}]
        self.assertEqual(prefix_delta(first,last),{"hits":29,"queries":50,"hit_rate":0.58})

    def test_cache_counter_reset_is_detected(self):
        with self.assertRaises(ValueError):
            prefix_delta([{"hits":10,"queries":25}],[{"hits":1,"queries":5}])
