import unittest, tempfile, json, sys
from pathlib import Path
import quick as q
class Quick(unittest.TestCase):
 def test_payload(self):
    r=q.payload('sys\n','Q',19,'s',False,None)
    self.assertEqual(r['messages'],[dict(role='system',content='sys\n'),dict(role='user',content='Q')])
    self.assertEqual(r['max_tokens'],98285)
    self.assertEqual(r['chat_template_kwargs'],{'enable_thinking':False})
    self.assertNotIn('seed',r);self.assertNotIn('thinking_token_budget',r)
    self.assertEqual((r['temperature'],r['top_p']),(.6,.95))
 def test_budget(self):
    r=q.payload('s','q',10,'u',True,32)
    self.assertEqual(r['thinking_token_budget'],32)
    self.assertEqual(r['chat_template_kwargs'],dict(enable_thinking=True,thinking_token_budget=32))
    self.assertIn('over_budget',q.issues('yes',True,3,False,4,False))
    self.assertIn('unexpected_thinking',q.issues('yes',False,None,False,1,False))
    with self.assertRaises(ValueError):q.payload('s','q',10,'u',False,2)
    with self.assertRaises(ValueError):q.payload('s','q',98304,'u',False,None)
 def test_health(self):
    with tempfile.TemporaryDirectory() as d:
        with self.assertRaises(RuntimeError):q.health(Path(d))
        self.assertFalse(list(Path(d).iterdir()))
 def test_needs(self):
    self.assertTrue(q.parse('needs','{"needs":[{"id":"C1","quote":"Q","text":"字"}]}',{'user':'Q'})['ok'])
    self.assertFalse(q.parse('needs','{}',{'user':'Q'})['ok'])
 def test_m2(self):
    self.assertTrue(q.parse('m2','- [7] test',{'column':3,'doc_ids':['7']})['ok'])
    self.assertFalse(q.parse('m2','- [8] test',{'column':3,'doc_ids':['7']})['ok'])
    self.assertTrue(q.parse('m2','body',{'column':4})['ok'])
    self.assertFalse(q.parse('m2','',{'column':1})['ok'])
 def test_m3(self):
    row='| P-ret | C1 | a | S1 第三列 | - | - | x | y | z |'
    self.assertEqual(len(q.parse('m3',row,{'width':9})['data']['events']),1)
    self.assertFalse(q.parse('m3',row.replace('P-ret','X'),{'width':9})['ok'])
 def test_isolation(self):
    self.assertEqual(q.user('needs',{'question':'abc','answer':'hidden'}),'abc')
    self.assertEqual(q.user('m2',{'messages':[{'role':'system','content':'old'},{'role':'user','content':'raw'}]}),'raw')
    with self.assertRaises(ValueError):q.user('needs',{'answer':'no'})
 def test_groups(self):
    a=q.salts(['AA','BB'])
    self.assertNotEqual(a['AA'],a['BB'])
    for gs in (['A','A'],['../escape'],[]):
        with self.assertRaises(ValueError):q.salts(gs)
 def test_scan(self):
    with self.assertRaises(ValueError):q.safe('x',b'g'+b'hp'+b'_abcd')
    with self.assertRaises(ValueError):q.safe('../x',b'ok')

 def test_response(self):
    r=q.payload('s','q',10,'u',True,2)
    raw=dict(usage=dict(prompt_tokens=10,completion_tokens=5),choices=[dict(token_ids=[1,2,3,248069,4],finish_reason='stop',message=dict(content='ok',reasoning='r'))])
    self.assertEqual(q.response(raw,r)[1]['flags'],['over_budget'])
    r=q.payload('s','q',10,'u',True,3)
    self.assertEqual(q.response(raw,r)[1]['flags'],[])
 def test_exact_bytes(self):
    with tempfile.TemporaryDirectory() as d:
        Path(d,'a.md').write_bytes(b'plain\r\n')
        a=q.argparse.Namespace(inputs=d,stage='m3',width=9)
        self.assertEqual(q.records(a)['a']['user'],'plain\r\n')
