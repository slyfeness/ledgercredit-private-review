"""CPU regression. No service, training data, or model loading."""
import os,tempfile,sys,types,json,time
from unittest.mock import patch
from bench_cw import ref,core,fast,torch,np,match,out
def compare(kw):
 a=ref(**kw); b=fast(**kw)
 assert all(match(a,b)),match(a,b)
 return b
def main():
 # mixed signs, empty and singleton groups, multiple tool gaps, first token offset, final run touching right edge
 masks=[[0]*9,[1]*9,[0,1,1,0,0,1,1,0,0],[1,0,1,0,1,0,1,0,1],[0,0,1,0,1,0,1,1,0],[0]*8+[1],[0,0,0,1,1,1,1,0,1],[1,1,0,1,0,1,0,0,0]]
 gen=torch.Generator().manual_seed(20261217)
 count=0
 for md in (torch.long,torch.bool,torch.float32):
  for dt in (torch.float64,torch.float32):
   for norm in (False,True):
    for zero in (False,True):
     kw=dict(eos_mask=torch.tensor(masks,dtype=md),index=np.array(['a','a','a','a','b','b','c','c'],dtype=object),
      token_level_rewards=torch.zeros(8,9),contribution_tensor=torch.zeros(8,9) if zero else torch.rand(8,9,generator=gen),
      outcome_rewards=torch.tensor([0,0,1,0,1,1,0,1],dtype=dt),epsilon=1e-6,norm_adv_by_std_in_grpo=norm)
     kw['index'][5]='singleton'
     compare(kw)
     count+=1
 import wire_hook
 # Stub only the HTTP-facing object; exercise the actual dispatch on the pinned estimator.
 def dummy():raise AssertionError('Judge must not be called')
 dummy.__globals__['client']=types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=dummy)))
 dummy.__globals__['_parse_round_response']=dummy
 manager=types.SimpleNamespace(llm_judge=dummy)
 before=core.get_adv_estimator_fn
 with tempfile.TemporaryDirectory(dir=out) as td,patch.dict(os.environ,{'WIRE_ATTEMPT':td,'GO2_FAST_PROFILE':'master-v1/bench/unit','GO2_WIRE_JUDGE_STEP':'2'}),patch.dict(sys.modules,{'verl.workers.reward_manager':types.SimpleNamespace(cw_grpo=manager)}),patch.object(core,'get_adv_estimator_fn',before):
  wire_hook.observe_judge()
  assert core.get_adv_estimator_fn('grpo') is before('grpo')
  called=core.get_adv_estimator_fn(core.AdvantageEstimator.CW_GRPO)
  assert fast in [x.cell_contents for x in called.__closure__]
  assert all(match(ref(**kw),called(**kw)))
  from pathlib import Path
  saved=torch.load(Path(td)/'cw-advantage-step2.pt',map_location='cpu',weights_only=True)
  assert all(match(ref(**kw),compare(saved)))
  os.environ['GO2_FAST_PROFILE']='disabled'
  assert ref in [x.cell_contents for x in core.get_adv_estimator_fn('cw-grpo').__closure__]
 data=dict(fixtures=count,outputs=['advantages','returns'],exact=True,dispatch=True,step2_roundtrip=True,other_methods_unchanged=True)
 print(data)
 (out/'TESTS.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':main()
