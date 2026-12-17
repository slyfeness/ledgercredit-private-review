"""Run the real driver call, capture and TensorDict writes. No API, training, or GPU."""
from cw_phases_input import *
from types import SimpleNamespace as NS
import tempfile
from unittest.mock import patch
import wire_hook
import cw_adv_phases as cp
assert Path(wire_hook.__file__).resolve().parent in (dest,Path('code').resolve())
def dummy():raise AssertionError('Unexpected Judge request')
dummy.__globals__['client']=NS(chat=NS(completions=NS(create=dummy)))
dummy.__globals__['_parse_round_response']=dummy
manager=NS(llm_judge=dummy)
native=rt.extract_judge_reward_tensor
def test():
 tests=0
 for dtype in [torch.bool,torch.long,torch.float32]:
  for empty in [False,True]:
   mask=torch.tensor([[0,0,0,0],[1,1,1,1],[1,0,0,1],[0,1,0,0]],dtype=dtype)
   if empty:mask=mask[:,:0]
   rows=[[dict(retrieval_reward=float(i+j),thinking_reward=float(-i*j)) for j in range(4)] for i in range(4)]
   for key in ['retrieval_reward','thinking_reward']:
    assert all(match([native(rows,key,mask)],[cp.extract(rows,key,mask)]))
    tests+=1
 print('small',tests,flush=True)
 return tests
def profile(i,temp):
 batch,contrib,check=data(i)
 os.environ['GO2_WIRE_JUDGE_STEP']=str(i)
 seen={}
 def capture(jr,key,mask):
  out=cp.extract_orig(jr,key,mask)
  seen[key]=out
  return out
 with patch.object(cp,'extract',capture):
  clocks={}
  with rt.marked_timer('adv',clocks,color='brown'):
   result=run(batch)
 assert result is batch
 ss=json.loads((Path(temp)/'cw-adv-phases.jsonl').read_text().splitlines()[-1])
 if i==1:
  tensor=torch.tensor(json.loads((Path(temp)/'cw-advantage-input.json').read_text())['contribution_tensor'],dtype=torch.float32)
 else:tensor=torch.load(Path(temp)/'cw-advantage-step2.pt',weights_only=True)['contribution_tensor']
 assert all(match([tensor],[contrib]))
 seen.update(contribution=tensor,advantages=batch.batch['advantages'],returns=batch.batch['returns'])
 hashes={k:digest(t) for k,t in seen.items()}
 if check:assert all(match(check,[seen['advantages'],seen['returns']]))
 assert ss['step']==i and 'adv' in clocks and ss['gpu_to_cpu_bytes']==0
 print('profile',ss,flush=True)
 return dict(timing=ss,hashes=hashes,archive_contribution=True)
if __name__=="__main__":
 cp.extract_orig=cp.extract
 fixtures=test()
 original_grpo=rt.core_algos.get_adv_estimator_fn('grpo')
 with tempfile.TemporaryDirectory(dir=dest) as tmp,patch.dict(os.environ,{'GO2_FAST_PROFILE':'master-v1/bench/cw-judge-d','GO2_MODE':'CW-GRPO','WIRE_ATTEMPT':tmp}),patch.dict(sys.modules,{'verl.workers.reward_manager':NS(cw_grpo=manager)}):
  wire_hook.observe_judge()
  wire_hook.observe_judge()
  assert rt.core_algos.get_adv_estimator_fn('grpo') is original_grpo
  for i in (2,1):
   row=profile(i,tmp)
   row['fixtures']=fixtures
   (dest/f'ADAPTER_{i}.json').write_text(json.dumps(row,indent=2)+'\n')
