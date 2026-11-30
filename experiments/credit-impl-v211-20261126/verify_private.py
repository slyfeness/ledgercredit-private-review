"""Frozen training-only parity and native execution-count audit; no Judge."""
from pathlib import Path
import contextlib
import importlib
import io
import json
import os
import runpy
import sys
sys.dont_write_bytecode = True
import types
from copy import deepcopy

TASK=Path(__file__).parent
OLD=TASK.parent/'credit-impl-v21-20261125'
REPO=Path(r'C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/redundancy-mechanism-analysis-phase1-ledger-sparse')
OUT=TASK/'results'
OUT.mkdir(exist_ok=True)
sys.path[:0]=[str(REPO/'ledger-grpo/src'),str(TASK/'reference'),str(OLD/'private_tests')]
from verify_baseline import compare
shim=types.ModuleType('credit_v211')
for name in ('config','events','utility','roles','allocate','group'):
    mod=importlib.import_module('ledger_grpo.credit.'+name)
    for key,value in vars(mod).items():
        if not key.startswith('__'):setattr(shim,key,value)
sys.modules['credit_v211']=shim
expected=json.loads((TASK/'reference/BASELINE_units_v211.internal.json').read_text(encoding='utf-8'))
counts=json.loads((TASK/'reference/EXEC_COUNTS.internal.json').read_text(encoding='utf-8'))['exec_counts']
(OUT/'EXEC_COUNTS.internal.json').write_text(json.dumps({'exec_counts':counts}),encoding='utf-8')
os.chdir(OUT)
with contextlib.redirect_stdout(io.StringIO()):
    runpy.run_path(str(TASK/'reference/make_baseline_v211.py'),run_name='__main__')
actual=json.loads((OUT/'BASELINE_units_v211.internal.json').read_text(encoding='utf-8'))
summary={'per_unit_v211':compare(expected,actual)}
stdout=io.StringIO()
with contextlib.redirect_stdout(stdout):
    runpy.run_path(str(TASK/'reference/test_credit_v211.py'),run_name='__main__')
text=stdout.getvalue()
(OUT/'test_credit_v211.ported.txt').write_text(text,encoding='utf-8')
summary['reference_test']={'stdout_lines_equal':text.splitlines()==(TASK/'reference/BASELINE_test_credit_v211.txt').read_text(encoding='utf-8-sig').splitlines(),
                           'all_passed':text.rstrip().endswith('ALL PASSED')}
# Execute the original v2.1 generator against patched functions with default counts.
# The sole added info.executions field has no v2.1 counterpart; compare all old fields.
sys.modules['credit_v21']=shim
patched_reward=shim.trajectory_reward
patched_group=shim.credit_for_group
def all_one_reward(records,derived,conds,outcome,waste_cost,params=shim.PARAMS):
    return patched_reward(records,derived,conds,outcome,waste_cost,params,
                          {i:1 for i in range(1,len(records)+1)})
def all_one_group(trajs,params=shim.PARAMS):
    return patched_group([dict(tr,exec_counts={i:1 for i in range(1,len(tr['records'])+1)}) for tr in trajs],params)
shim.trajectory_reward=all_one_reward
shim.credit_for_group=all_one_group
with contextlib.redirect_stdout(io.StringIO()):
    runpy.run_path(str(OLD/'reference/make_baseline.py'),run_name='__main__')
shim.trajectory_reward=patched_reward
shim.credit_for_group=patched_group
legacy=json.loads((OUT/'BASELINE_units.internal.json').read_text(encoding='utf-8'))
def strip_added(value):
    if isinstance(value,dict):return {k:strip_added(v) for k,v in value.items() if k!='executions'}
    if isinstance(value,list):return [strip_added(v) for v in value]
    return value
summary['all_counts_one_v21']=compare(json.loads((OLD/'reference/BASELINE_units.internal.json').read_text(encoding='utf-8')),strip_added(legacy))
summary['all_counts_one_v21']['excluded_new_metadata_field']='info.executions'
from ledger_grpo.credit.tokens import units_from_stages
from ledger_grpo.credit.schema import Trajectory
from ledger_grpo.credit.group import credit_for_group
from ledger_grpo.credit.config import CreditConfig
from ledger_grpo.credit.metrics import collect_credit_metrics
from ledger_grpo.credit.allocate import length_tertiles
import test_credit_v2 as TT
derived_counts={};rows=[]
split=json.loads((TASK.parent/'chain-v122-all14-20261125/input/split.json').read_text(encoding='utf-8'))
# Assert training-only against the previously verified frozen split layout.
train=set(map(str,split.get('train_ids',split.get('train',[]))))
test=set(map(str,split.get('test_ids',split.get('test',[]))))
assert train and test and not (set(counts)&test) and set(counts)<=train
for q in expected['ids']:
    path=OLD/'private_inputs/originals'/f'{q}__rep1.json'
    raw=json.loads(path.read_bytes())
    rounds=[r for r in raw['rounds'] if r.get('request_sent') and r.get('response_received')]
    stages=[];offset=0
    for index,r in enumerate(rounds):
        if not r.get('tool_calls'):continue
        events=[e for e in raw['tool_events'] if e['round_id']==r['round_id']]
        generated=len(r['raw_response']['choices'][0]['token_ids'])
        stages.append(dict(model_call_index=index,span_id=0,gen_token_range=[offset,offset+generated],unit_type='tool_stage',
            tool_events=[dict(event_id=str(e.get('event_id',str(r['round_id'])+':'+str(e['tool_ordinal']))),tool_name='search',obs_tokens=0) for e in events]))
        offset+=generated
    units=units_from_stages(stages)
    row=Trajectory(q,0,units,{'Y':False,'submitted':False}).to_credit_dict()
    derived_counts[q]={str(k):v for k,v in row['exec_counts'].items()}
    rows.append({'query_id':q,'records':len(units),'executions':row['tool_call_count']})
summary['native_exec_counts']=compare(counts,derived_counts)
summary['native_exec_counts'].update(trajectories=len(rows),records=sum(r['records'] for r in rows),executions=sum(r['executions'] for r in rows))
(OUT/'native_exec_counts.internal.json').write_text(json.dumps({'exec_counts':derived_counts,'rows':rows},indent=2),encoding='utf-8')
groups,gold=TT.groups();trajs=[]
for q in expected['ids']:
    records,derived,conds,tokens=TT.load(q)
    trajs.append(dict(qid=q,rollout=0,records=records,derived=derived,conds=conds,tokens=tokens,
                      outcome={'Y':groups[q]=='C','submitted':groups[q] in ('C','W')},gold=gold.get(q),
                      exec_counts={int(k):v for k,v in counts[q].items()}))
cuts=length_tertiles(n for tr in trajs for u,n in tr['tokens'].items() if u!='F')
credits=[]
for i in range(0,len(trajs),8):credits.extend(credit_for_group(trajs[i:i+8],CreditConfig.from_preset('D'),length_cutpoints=cuts))
summary['D_44']=collect_credit_metrics(trajs,credits,groups=[list(range(i,min(i+8,len(trajs)))) for i in range(0,len(trajs),8)])['modules']
before=[]
for i in range(0,len(trajs),8):before.extend(credit_for_group(trajs[i:i+8],CreditConfig.from_preset('C_W')))
independent={}
for role in ('C','R'):
    for kind in ('length','position'):
        a,b=[],[]
        for tr,pre,post in zip(trajs,before,credits):
            units=[u for u in pre['role'] if u!='F']
            for index,u in enumerate(units):
                value=tr['tokens'].get(u,0) if kind=='length' else index/max(1,len(units)-1)
                if pre['role'][u]==role:a.append(value)
                if post['role'][u]==role:b.append(value)
        independent[role+'_'+kind]=max(abs(sum(x<=v for x in a)/len(a)-sum(x<=v for x in b)/len(b)) for v in set(a+b))
assert independent==summary['D_44']['shuffle_ks_batch']
summary['D_44']['independent_pooled_ecdf_equal']=True
summary['judge_calls']=0
summary['training_only_ids']=expected['ids']
(OUT/'PARITY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False))
assert all(not summary[k]['mismatches'] for k in ('per_unit_v211','all_counts_one_v21','native_exec_counts'))
assert all(summary['reference_test'].values())
