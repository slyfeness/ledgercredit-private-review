"""Diagnose signed zeros in crop wrapper and test second-step scores on explicit fixtures."""
from bench_cw import *
from trim_cw import crop
from collections import defaultdict
kw,archive=prepare()
T=int(torch.where(kw['eos_mask'].any(dim=0))[0][-1])+1
result={'crop':[]}
for a,b in zip(crop(**kw),archive):
 assert torch.equal(a,b) and a.dtype==b.dtype==torch.float64
 different=a.view(torch.int64)!=b.view(torch.int64)
 assert not different[:,:T].any() and (a[different]==0).all() and torch.signbit(b[different]).all() and not torch.signbit(a[different]).any()
 result['crop'].append(dict(negative_zero_padded_to_positive=int(different.sum()),rows=int(different.any(1).sum()),valid_token_changes=int(different[kw['eos_mask'].bool()].sum())))
# Isolate the score values. No attempt to infer true positions or training groups from a turn count.
events=defaultdict(dict)
for l in (d/'judge-events.jsonl').open():
 e=json.loads(l)
 if e['step']!=2:continue
 r=e['final_parsed']
 events[e['reward_batch_row']][e['round_index']]=r['retrieval_reward']*r['thinking_reward']
n=sum(map(len,events.values()))
assert n==173 and len(events)==40
# Each synthetic test row has one valid token per supplied score and a separate final token.
B=2*len(events)
L=2*max(map(len,events.values()))+1
m=torch.zeros((B,L),dtype=torch.long)
v=torch.zeros((B,L),dtype=torch.float32)
for i,ev in enumerate(events.values()):
 assert sorted(ev)==list(range(len(ev)))
 for j,p in ev.items():
  m[2*i:2*i+2,j*2]=1
  v[2*i:2*i+2,j*2]=p
 m[2*i:2*i+2,len(ev)*2]=1
v=v/torch.clamp(v.sum(1,keepdim=True),min=1e-6)
args=dict(token_level_rewards=torch.zeros_like(v),outcome_rewards=torch.tensor([1.,0.]*len(events),dtype=torch.float64),contribution_tensor=v,eos_mask=m,index=np.repeat(np.arange(len(events)),2))
ok=match(ref(**args),fast(**args))
assert all(ok)
result['step2_score_fixture']=dict(real_scores=n,scored_rows=len(events),synthetic_masks_groups_and_outcomes=True,real_batch=False,byte_equal=ok)
print(result)
(out/'DIAGNOSTIC.json').write_text(json.dumps(result,indent=2)+'\n')
