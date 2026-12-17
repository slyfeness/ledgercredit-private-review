from pathlib import Path
import os, ast, json, difflib,torch,numpy as np,collections
root=Path.cwd()
stage=root/"staging/master_plan_v1"
trainer=root/"work/CW-GRPO/verl/trainer/ppo/ray_trainer.py"
launcher=root/"code/resume.py"
old='                            batch.non_tensor_batch.update({k: np.array(v) for k, v in reward_extra_infos_dict.items()})'
new='''                            # CW prefixes have a different number of rounds for each trajectory.
                            # Preserve the original list and its order, even for rectangular batches.
                            def pack_reward_info(k, v):
                                if k != "judge_results":
                                    return np.array(v)
                                rows = np.empty(len(v), dtype=object)
                                for idx, row in enumerate(v):
                                    rows[idx] = row
                                return rows
                            batch.non_tensor_batch.update({k: pack_reward_info(k,v) for k,v in reward_extra_infos_dict.items()})'''
point='        elif not tool_failure and previous_status["status"]!="environment_retrieval_timeout":'
add='''        elif previous_status["status"]=="unclassified" and mode=="CW-GRPO" and "np.array(v) for k, v in reward_extra_infos_dict" in raw and "ValueError: setting an array element with a sequence" in raw and not (last/"metrics.jsonl").exists():
            stamp("RAGGED_METADATA_RETRY "+name)
            stage=3
'''+point
patch=[]
files={}
for path,before,after in [(trainer,old,new),(launcher,point,add)]:
 text=path.read_text()
 assert text.count(before)==1 and not path.is_symlink()
 v=text.replace(before,after)
 ast.parse(v)
 rel=str(path.relative_to(root))
 patch.extend(difflib.unified_diff(text.splitlines(True),v.splitlines(True),'a/'+rel,'b/'+rel))
 files[path]=v
names=('pack_reward_info','extract_judge_reward_tensor')
defs=[f for f in ast.walk(ast.parse(files[trainer])) if isinstance(f,ast.FunctionDef) and f.name in names]
assert len(defs)==2
ns=dict(np=np,torch=torch)
exec(compile(ast.Module(defs,type_ignores=[]),str(trainer),'exec'),ns)
pack=ns["pack_reward_info"]
d=root/'cases/fast/master-v1/bench/01-projection/CW-GRPO-4B/attempt-2'
events=[json.loads(row) for row in (d/'judge-events.jsonl').open()]
examples=[[] for _ in range(128)]
for e in sorted(events,key=lambda e:(e['reward_batch_row'],e['round_index'])):
 r=examples[e['reward_batch_row']]
 assert e['round_index']==len(r)
 r.append(e['final_parsed'])
bad=False
try:np.array(examples)
except ValueError:bad=True
assert bad
# Reuse the actual scored rounds. Unjudged rows in this fixture only receive synthetic zeros.
for i,row in enumerate(examples):
 if not row:examples[i]=[dict(retrieval_reward=0,thinking_reward=0) for _ in range(1+i%10)]
for x in [examples,examples[:1]*128]:
 data=pack('judge_results',x)
 assert data.shape==(128,) and all(a is b for a,b in zip(data,x))
 ix=np.random.default_rng(42).permutation(128)
 mask=torch.zeros((128,30),dtype=torch.bool)
 for i,j in enumerate(ix):mask[i,2:3*len(x[j]):3]=1
 for k in ['retrieval_reward','thinking_reward']:
  result=ns['extract_judge_reward_tensor'](data[ix],k,mask)
  expect=torch.tensor([a[k] for j in ix for a in x[j]],dtype=torch.float32)
  assert torch.equal(result[mask],expect)
assert pack("answer_reward",[1.,0.]).dtype==np.float64
report=dict(numpy=np.__version__,reproduced=bad,real_prefix_scores=len(events),trajectories_scored=len(set(e['reward_batch_row'] for e in events)),rows=128,synthetic_zero_rows=128-len(set(e['reward_batch_row'] for e in events)),rectangular=True,permutation_seed=42,changed_scores=0)
print(report)
(stage/'CW_METADATA_CPU.json').write_text(json.dumps(report,indent=2)+'\n')
(stage/'CW_METADATA.patch').write_text(''.join(patch))
if '--install' in __import__('sys').argv:
 for p,v in files.items():
  tmp=p.with_suffix('.ragged-prepare')
  with tmp.open('x') as fp:fp.write(v)
  tmp.replace(p)
