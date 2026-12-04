import unittest

from restore_render import document_group, recover_headers, separate_prose_sections, recover_structured_id


class RestoreTests(unittest.TestCase):
    def test_physical_fragment_ids_map_only_to_this_observation(self):
        sources = [{"source": "S7/D1", "doc": "42"}, {"source": "S7/D3", "doc": "55"}]
        self.assertEqual(document_group("S7/D1–S7/D3", "", sources), ["42", "55"])
        self.assertEqual(document_group("S8/D1", "", sources), [])
        self.assertEqual(document_group("文档 55", "", sources), ["55"])
        self.assertEqual(document_group("文档编号 55", "", sources), ["55"])
        self.assertEqual(document_group("42、55", "", sources), ["42", "55"])

    def test_fragment_header_recovery_needs_visible_source_and_correct_id(self):
        blocks = [{"kind": "observation", "id": "O7", "source": "S7/D3", "doc": "55"}]
        self.assertEqual(recover_headers("[材料 S7/D3 / 文档 55]\n原文", blocks),
                         "[材料 O7 / 55]\n原文")
        self.assertEqual(recover_headers("[材料 S7/D3 / 文档 42]", blocks),
                         "[材料 S7/D3 / 文档 42]")

    def test_unparsed_group_header_still_breaks_previous_record(self):
        raw = "[材料 O15 / 42]\n材料内容：A\n[材料 O16、O17 / 55]\n材料内容：B"
        blocks = separate_prose_sections(raw)
        self.assertEqual(len(blocks), 2)
        self.assertNotIn("：B", blocks[0])

    def test_structured_id_recovery_preserves_raw_identifier(self):
        record = {"kind": "observation", "id": "S7/D3", "doc": "55", "fields": {}}
        blocks = [{"kind": "observation", "id": "O7", "source": "S7/D3", "doc": "55"}]
        self.assertEqual(recover_structured_id(record, blocks)["id"], "O7")
        self.assertEqual(recover_structured_id(record, blocks)["id_as_reported"], "S7/D3")


if __name__ == "__main__":
    unittest.main()
