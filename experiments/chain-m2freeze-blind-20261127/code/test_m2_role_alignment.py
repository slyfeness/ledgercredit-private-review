import unittest

from ledger_v201 import augment_roles
from upstream_v214 import merge_linked_roles


class TestRoleAlignment(unittest.TestCase):
    def resolve(self, old, answer, linked, condition_roles):
        case={"conditions":[{"id":"c1","text":"A condition"},{"id":"A","text":"Asked: entity"}]}
        raw={"answer_role":old,"linked_roles":linked,"condition_roles":condition_roles}
        mapped=merge_linked_roles(augment_roles(case,raw))
        self.assertEqual(mapped["answer_role"],answer)
        return mapped

    def test_mismatched_answer_uses_valid_a_and_restores_linked_role(self):
        mapped=self.resolve("expert","article",[],{"c1":"expert","A":"article"})
        self.assertFalse(mapped["role_fallback"])
        self.assertTrue(mapped["r0_answer_role_aligned"])
        self.assertEqual(mapped["linked_roles"],["expert"])

    def test_old_linked_a_moves_to_answer_role(self):
        mapped=self.resolve("owner","building",["building"],{"c1":"owner","A":"building"})
        self.assertFalse(mapped["role_fallback"])
        self.assertTrue(mapped["r0_answer_role_aligned"])
        self.assertEqual(mapped["linked_roles"],["owner"])

    def test_incomplete_or_invalid_role_map_still_falls_back(self):
        for roles in ({"A":"article"},{"c1":"Bad Role","A":"article"},{"c1":"expert","A":"Bad Role"}):
            with self.subTest(roles=roles):
                mapped=self.resolve("expert","target_entity",[],roles)
                self.assertTrue(mapped["role_fallback"])
                self.assertFalse(mapped["r0_answer_role_aligned"])
