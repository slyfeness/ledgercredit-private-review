import unittest, os, json
from pathlib import Path
from unittest.mock import patch
class Contracts(unittest.TestCase):
 def test_sources(self):
  import importlib.util
  self.assertIsNotNone(importlib.util.find_spec('integrate'))
  from integrate import stage
  stage()
 def test_ret(self):
  import importlib.util
  self.assertIsNotNone(importlib.util.find_spec('wiki18'))
  from wiki18 import Wiki18
  r=Wiki18('http://127.0.0.1:8000/retrieve')
  with patch.object(r,'fetch',return_value={'result':[[{'document':{'id':'A','contents':'T\nP'},'score':1}]]}):
   ids,doc=r.retrieve(['Q'],topk=1)
   self.assertEqual(doc[0][0],'T\nP')
   self.assertEqual(ids[0][0],'A')
 def test_eg_contract(self):
  from eg_recipe import first_turns,score
  self.assertEqual(first_turns(['a','b'],{1:1,2:1,3:2},{'a':3,'b':None}),[2,None])
  rows=[dict(turns=3,first=x,outcome=1,malformed=False,qid='q',K=3) for x in ([1,None,None],[None,1,None],[None,None,1],[None,1,2])]
  res=score(rows+[dict(timeout=True)])
  self.assertIsNone(res[-1])
  self.assertEqual(res[0]['levels'],[1,2,2])
  self.assertEqual(res[3]['levels'][-1],3)
  self.assertEqual(res[3]['coverage'],2/3)
 def test_values(self):
  from unit_io import run
  batches=dict(run())
  self.assertEqual(len(batches),15)
  for method in ('GRPO','CW-GRPO'):
   for mode in ('failure','success'):
    for r in batches[method+'/'+mode]:self.assertFalse(any(r['advantages']))
  self.assertTrue(any(a for row in batches['GiGPO/success'] for a in row['advantages']))
  self.assertFalse(any(a for row in batches['GiGPO/failure'] for a in row['advantages']))
  m=batches['CW-GRPO/mixed']
  self.assertEqual(m[0]['advantages'][0],0)
  self.assertTrue(m[0]['advantages'][-1]>0)
  self.assertEqual(m[1]['advantages'],batches['GRPO/mixed'][1]['advantages'])
  self.assertEqual(batches['DeepRAG-RL/success'][7]['reward'],.5)
  self.assertEqual(batches['DeepRAG-RL/failure'][0]['reward'],0)
  self.assertEqual(batches['DeepRAG-RL/failure'][1]['reward'],.1)
  a=[i for r in batches['GiGPO/failure'] for i in r['anchor_group']]
  self.assertEqual(len(a),len(set(a)))
