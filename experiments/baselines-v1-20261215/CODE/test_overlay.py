import unittest, ast, os, json, subprocess
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import __future__
from upstream import root
W=Path(os.environ['w']); I=W/'integrated'
def func(path,name,env):
 node,=[n for n in ast.walk(ast.parse(path.read_bytes())) if isinstance(n,ast.FunctionDef) and n.name==name]
 node.decorator_list=[]
 exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec',flags=__future__.annotations.compiler_flag),env)
 return env[name]

class Overlay(unittest.TestCase):
 def test_eg_path(self):
  import torch, sys, eg_recipe
  self.assertEqual((I/'CW-GRPO/verl/trainer/ppo/eg_recipe.py').read_bytes(),Path(eg_recipe.__file__).read_bytes())
  f=func(I/'CW-GRPO/verl/trainer/ppo/ray_trainer.py','compute_advantage',dict(AdvantageEstimator=NS(GAE='gae',GAE_ROUND='gae-round',GRPO='grpo')))
  x=NS(batch=dict(response_mask=torch.tensor([[1,0,1],[1,0,1]])),non_tensor_batch={'uid':['a','a']})
  with self.assertRaises(RuntimeError):eg_recipe.reward(x)
  x.non_tensor_batch['eg_annotation']=[dict(qid='a',turns=2,K=1,first=[v],outcome=y,malformed=False) for v,y in [(1,1),(None,0)]]
  self.assertEqual(eg_recipe.reward(x)[0].tolist(),[[0,0,1],[0,0,0]])
  with patch.dict(sys.modules,{'verl.trainer.ppo.eg_recipe':eg_recipe}):
   y=f(x,'eg-grpo')
   self.assertTrue(y.batch['advantages'][0,0]>0)
   self.assertTrue(y.batch['advantages'][1,0]<0)
   self.assertFalse(y.batch['advantages'][:,1].any())
 def test_wiki_contract(self):
  from wiki18 import Wiki18
  def fake(query_list,num,return_score):
   assert num==3 and query_list==['Q'] and return_score
   return [[{'contents':'T\nP','id':str(i)} for i in range(3)]],[[1.,.9,.8]]
  fn=func(root('CW-GRPO')/'examples/sglang_multiturn/search_r1_like/local_dense_retriever/retrieval_server.py','retrieve_endpoint',dict(retriever=NS(batch_search=fake)))
  obj=fn(NS(queries=['Q'],topk=3,return_scores=True))
  fmt=func(I/'verl-agent/agent_system/environments/env_package/search/third_party/skyrl_gym/tools/search.py','_passages2string',{})
  self.assertIn('Doc 3: T\nP',fmt(obj['result'][0]))
  with patch.object(Wiki18,'fetch',return_value=obj):
   a,b=Wiki18('http://127.0.0.1:8000/retrieve').retrieve(['Q'],3)
   self.assertEqual(a.shape,(1,3))
   self.assertEqual(b[0][1],'T\nP')
 def test_guard(self):
  for path in json.loads(Path('CHECKS/overlay.json').read_text()).values():
   if not isinstance(path,dict) or 'scripts' not in path:continue
   for script in path['scripts']:
    f=next(I.glob('*/'+script))
    text=f.read_text()
    self.assertIn('AUTHORIZED_VALIDATION_FILE',text)
    self.assertIn('CPU_INTEGRATION_ONLY',text.splitlines()[0])
  self.assertIn('EG_NNODES',(I/'CW-GRPO/eg_recipe.sh').read_text())

 def test_policy(self):
  import eg_recipe,torch
  self.assertTrue(hasattr(eg_recipe,'policy_loss'))
  old=torch.zeros(2,3);new=torch.log(torch.tensor([[2.,1.,1.],[.5,1.,1.]]))
  adv=torch.tensor([[1.,100.,100.],[-1.,0.,-1.]])
  mask=torch.tensor([[1,0,0],[1,0,1]])
  value,_=eg_recipe.policy_loss(old,new,adv,mask,'seq-mean-token-mean',NS(clip_ratio=.2))
  self.assertAlmostEqual(float(value),-(1.2+(-.8-1.)/2)/2,places=6)

 def test_write_isolation(self):
  import tempfile
  from integrate import place
  with tempfile.TemporaryDirectory() as p:
   source=Path(p)/'source'; target=Path(p)/'overlay'
   source.write_bytes(b'original');target.symlink_to(source)
   place(target,b'new')
   self.assertEqual(source.read_bytes(),b'original')
   self.assertEqual(target.read_bytes(),b'new')
   self.assertFalse(target.is_symlink())

 def test_deep_empty_and_real_formatting(self):
  from wiki18 import Wiki18
  import numpy as np
  engine=Wiki18('http://127.0.0.1:8000/retrieve')
  fn=func(I/'Search-R1-for-DeepRAG/search_r1/llm_agent/generation.py','batch_bm25_search',{})
  env=NS(retriever=engine,config=NS(topk=3))
  with patch.object(engine,'fetch',side_effect=AssertionError('unexpected empty fetch')):
   self.assertEqual(fn(env,[]),[])
  with patch.object(engine,'fetch',return_value={'result':[[{'document':{'contents':str(i)}} for i in range(3)]]}):
   self.assertEqual(fn(env,['X']),['Context:\n[1] 0\n[2] 1\n[3] 2\n'])
 def test_deep_count(self):
  import unit_io,contextlib,io
  dr=unit_io.load()[-1]
  f=func(root('Search-R1-for-DeepRAG')/'verl/trainer/main_ppo.py','_select_rm_score_fn',{'qa_em':NS(compute_score_em=dr['compute_score_em'])})('musique')
  with contextlib.redirect_stdout(io.StringIO()):
   for n,value in [(0,1.1),(1,1.0),(3,.8),(8,.5)]:
    self.assertAlmostEqual(f("Let's search "*n+'<answer short>right</answer short>',{'target':['right']}),value)
