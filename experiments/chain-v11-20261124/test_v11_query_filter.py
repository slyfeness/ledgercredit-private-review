import unittest
from v11_runner import query_only_words

class QueryFilterTests(unittest.TestCase):
    def test_keeps_years_and_raw_spelling_excluding_question_and_known_name(self):
        self.assertEqual(query_only_words(
            ["The Ada Lovelace, prize — 1889 Oxford 1889", "OXFORD and historical records"],
            "What prize is asked for?", ["Ada Lovelace"]),
            ["1889","Oxford","historical","records"])

    def test_keeps_additional_digits_even_from_entity_name(self):
        self.assertEqual(query_only_words(["Series 9 in 2020"],"series",["Series 9"]),["9","2020"])
