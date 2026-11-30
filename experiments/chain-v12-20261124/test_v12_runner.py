import unittest
from v12_runner import restriction_errors, select_sentences, tokens_for_claim, fact_rows, validate_q4, normalize_q3


class V12Tests(unittest.TestCase):
    def test_old_words_and_known_names_are_not_restrictions(self):
        question = "Which work combined awards from the 1990s?"
        scope = "awards from the 1990s"
        self.assertEqual(restriction_errors([{"words":"combining '90s","question_phrase":scope}],question,[])[0]["reason"],"question_words")
        self.assertEqual(restriction_errors([{"words":"The Museum (building)","question_phrase":scope}],question,["Museum"])[0]["reason"],"known_object")
        self.assertFalse(restriction_errors([{"words":"1993","question_phrase":scope}],question,[]))

    def test_selection_caps_full_and_keyword_docs(self):
        docs=[{"docid":"D1","title":"Ada Lovelace","sentences":[{"id":f"D1-{i}","text":"filler"} for i in range(72)]},
              {"docid":"D2","title":"Other","sentences":[{"id":f"D2-{i}","text":"mathematician 1840"} for i in range(15)]},
              {"docid":"D3","title":"No match","sentences":[{"id":"D3-1","text":"hi"}]}]
        result, log = select_sentences(docs,["Ada Lovelace"],[{"text":"mathematician in 1840"}])
        self.assertEqual([len(doc["sentences"]) for doc in result],[60,10,0])
        self.assertEqual([len(row["kept_ids"]) for row in log],[60,10,0])

    def test_titleless_document_can_still_be_selected_by_text(self):
        docs=[{"docid":"D1","title":None,"sentences":[{"id":"D1-1","text":"Ada Lovelace visited."}]}]
        selected, log=select_sentences(docs,["Ada Lovelace"],[])
        self.assertEqual(selected[0]["title"],None)
        self.assertEqual(log[0]["mode"],"name")

    def test_cites_must_be_ids_actually_shown(self):
        parsed={"facts":[{"about":"Ada","condition":"A","fact":"fact","ids":["D1-1"],"effect":"满足","explicit":"否"},
                         {"about":"Ada","condition":"A","fact":"bad","ids":["D1-2"],"effect":"满足","explicit":"是"}]}
        rows, dropped=fact_rows(parsed,{"A"},{"D1-1"})
        self.assertEqual(rows[0]["conditions"],[{"id":"A","effect":"支持"}])
        self.assertEqual(rows[0]["strength"],"推断")
        self.assertEqual(len(dropped),1)

    def test_claim_tokens_find_counts_year_and_names(self):
        self.assertEqual(tokens_for_claim("该剧在1993年有1,005集，作者是 Ada M. Lovelace。"), ["1993","1,005","Ada M. Lovelace"])

    def test_missing_q3_is_not_mapped_to_ignored(self):
        verdict,claims,errors=normalize_q3({"verdicts":{"E1@1":"用了"},"claims":[]},{"E1@1","E2@1"})
        self.assertEqual(verdict,{"E1@1":"用了"})
        self.assertFalse(errors)
        self.assertNotIn("E2@1",verdict)

    def test_q4_cannot_name_a_dropped_alias_as_answer(self):
        self.assertTrue(validate_q4({"answer":"Ada Lovelace","linked":[],"dropped":[{"object":"The Ada Lovelace (artist)","reason":"x"}]},{"A"}))
