import unittest
from pathlib import Path
from run_v13 import groups, cap_tokens, message_payload, parse
from assess_v13 import quote_matches, program_checks, matches_answer

class MatrixTests(unittest.TestCase):
    def test_sizes(self):
        roster={'fresh': {f'fresh_{i}': 5 for i in range(10)}, 'orig': {str(i): 6 for i in range(20)}}
        self.assertEqual([len(x[3]) for x in groups('qwen27b',roster)],[10,10,10,10,20,20])
        self.assertEqual([len(x[3]) for x in groups('deepseek',roster)],[10,10])
    def test_tokens(self):
        self.assertEqual(cap_tokens(65000),32768)
        self.assertEqual(cap_tokens(82000),15792)
        with self.assertRaises(ValueError):
            cap_tokens(98200)
    def test_payload(self):
        msg=[{'role':'user','content':'test'}]
        q=message_payload('qwen27b','test-pass1',msg,8000)
        d=message_payload('deepseek','test-pass1',msg)
        self.assertTrue(q['chat_template_kwargs']['enable_thinking'])
        self.assertEqual((q['temperature'],q['top_p']),(0.6,0.95))
        self.assertNotEqual(q['cache_salt'],message_payload('qwen27b','test-pass2',msg,8000)['cache_salt'])
        self.assertEqual(d['model'],'deepseek-reasoner')
        self.assertNotEqual(d['user_id'],message_payload('deepseek','test-pass2',msg)['user_id'])
        self.assertEqual(parse('JSON follows\n{"steps": []}'),{'steps':[]})

class AuditTests(unittest.TestCase):
    def test_quote_normalization(self):
        self.assertTrue(quote_matches('“含 空格”','"含空格" 后面'))
        self.assertFalse(quote_matches('','有内容'))
        self.assertTrue(quote_matches('',''))
    def test_program_checks(self):
        model={1:{'mechanisms':['原地打转','重复核实'],'holding':'候选'},2:{'mechanisms':['重复核实'],'holding':'候选'},3:{'mechanisms':['有进展']},4:{'mechanisms':['重复核实']}}
        meta={'outcome':'N','steps':[{'K':3},{'K':2},{'K':1},{'K':0}]}
        labels, changes=program_checks(model,meta,13)
        self.assertEqual(labels[1],{'该交没交'})
        self.assertEqual(labels[2],{'原地打转','该交没交'})
        self.assertEqual(labels[4],{'重复核实'})
        self.assertIn('原地打转',model[1]['mechanisms'])
    def test_name_matching(self):
        self.assertTrue(matches_answer('we found Thorn','Rina Thorn'))
        self.assertFalse(matches_answer('we found Thornwood','Rina Thorn'))

if __name__=='__main__':
    unittest.main()
