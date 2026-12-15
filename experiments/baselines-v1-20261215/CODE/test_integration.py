import unittest, importlib.util, os, math
class Integration(unittest.TestCase):
 def test_input(self):
  self.assertIsNotNone(importlib.util.find_spec('prepare_train'))
  from prepare_train import project, convert
  row=project(b'{"id":"synthetic","question":"Q?","answer":"X","answer_aliases":["Y"],"paragraphs":[]}')
  for source in ['CW-GRPO','verl-agent','Search-R1-for-DeepRAG']:
   x=convert(source,row,0)
   self.assertIn('Q?',x['prompt'][-1]['content'])
   self.assertEqual(x['reward_model']['ground_truth']['target'],['X','Y'])
 def test_eg(self):
  self.assertIsNotNone(importlib.util.find_spec('eg_recipe'))
  from eg_recipe import score
  def trial(y,bad=False):
   return dict(qid='q',K=2,first=[1,2],turns=3,outcome=y,malformed=bad)
  x=score([trial(1),trial(0,True)])
  self.assertEqual(x[0]['r'],[.5,.5,0])
  self.assertEqual(x[1]['r'],[.5,.5,-1])
  self.assertAlmostEqual(x[1]['returns'][0],.975)
  self.assertEqual(x[1]['returns'][-1],-1)
  self.assertTrue(x[0]['advantages'][0]>0)
  with self.assertRaises(ValueError):score([dict(trial(1),first=[4,None])])
  with self.assertRaises(ValueError):score([dict(trial(1),first=[])])
 def test_real(self):
  self.assertIsNotNone(importlib.util.find_spec('unit_io'))
  from unit_io import run
  for name,batch in run():
   self.assertEqual(len(batch),8)
   for r in batch:
    self.assertEqual(len(r['advantages']),r['turns'])
    self.assertTrue(all(map(math.isfinite,r['advantages'])))
 def test_route(self):
  self.assertIsNotNone(importlib.util.find_spec('wiki18'))
  from wiki18 import reply
  stub=lambda q,k:[[{'document':{'contents':'A\nB'},'score':1.0}] for _ in q]
  for k,v in [('queries',['Q']),('query','Q')]:
   self.assertEqual(reply({k:v,'topk':1,'return_scores':True},stub)['result'][0][0]['document']['contents'],'A\nB')
if __name__=='__main__':unittest.main()
