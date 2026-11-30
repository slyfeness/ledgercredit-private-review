import unittest
from audit_r4 import answer_comparison, quote_audit

class R4AuditTests(unittest.TestCase):
    def test_every_quote_must_match_same_step(self):
        out=quote_audit('说「One  two」与「Other」', 'One\ntwo')
        self.assertEqual(out['valid'], [True,False])
        self.assertFalse(out['passed'])
        self.assertTrue(quote_audit('无调用后思考','')['passed'])
        self.assertFalse(quote_audit('无引文','One')['passed'])
    def test_document_and_step_differences(self):
        docs=[{'step':1,'docs':[{'doc':'s:1'},{'doc':'s:2'}]},
              {'step':2,'docs':[{'doc':'s:4'}]}]
        gold={'hits':[{'step':1,'docid':'s:1'},{'step':2,'docid':'s:4'}]}
        output={'answer_path':{'answer_seen':[{'step':1,'doc':'1'},{'step':1,'doc':'2'}]}}
        diff=answer_comparison(output,gold,docs)
        self.assertEqual(diff['missing_steps'],[2])
        self.assertEqual(diff['missing_docs'],[(2,'s:4')])
        self.assertEqual(diff['extra_steps'],[])
        self.assertEqual(diff['extra_docs'],[(1,'s:2')])

