import re,random,subprocess,json,hashlib,collections,sys,os,io
from pathlib import Path
from collections import Counter,defaultdict
def sha(b):return hashlib.sha256(b).hexdigest()
ssh=['ssh','-o','BatchMode=yes','-o','ProxyCommand=none','-o','ProxyJump=none','zhurong-hpc']
root='/file_storage01/home/weiyu/lanyi/projects/新实验/reports/MUSIQUE_GRPO_QWEN35_4B_20261211/evidence_exists_v2/'
batch='acceptance_batch01/'
def get(path):
    return subprocess.check_output(ssh+['cat '+(path if path.startswith('/') else root+path)])
index=get('QUESTION_EVIDENCE.json')
rows=json.loads(index)
def pool(split,hop=None):return [r['id'] for r in rows if r['split']==split and r['full_evidence'] and (hop is None or r['hop_count']==hop)]
ev=random.Random(20261211).sample(pool('dev'),100)
rng=random.Random(20261211)
tr=rng.sample(pool('train',3),792)+rng.sample(pool('train',4),208)
rng.shuffle(tr)
def listsha(lst):return sha(('\n'.join(lst)+'\n').encode())
runs_b=get(batch+'ROLLOUTS.json')
rewards_b=get(batch+'REWARDS.json')
runs=json.loads(runs_b)['runs']
scored=json.loads(rewards_b)['scored']

rewards={s['run_id']:s['reward'] for s in scored}
def outcome(r):return 'N' if not r['with_final'] else 'C' if rewards[r['run_id']] else 'W'

byid=defaultdict(list)
for r in runs:byid[r['question_id']].append(r)
allzero={q for q,rr in byid.items() if all(not rewards[r['run_id']] for r in rr)}

assert sha(index)=='64fbf869d3cc86e4d78c81e0c5a74dbb2244ae0ceee02293196b7a2568ec4a42'
assert sha(runs_b)=='95de493ad004399e3e678156356264e11b3166c160c385d556936ab3d7ee5a55'
assert sha(rewards_b)=='bd917d19938ad8fd25050865bb5e80067dd55348b2aa9d430789afdac09685c6'
assert len(set(tr))==1000 and len(set(ev))==100 and not set(tr)&set(ev)
assert Counter(x[0] for x in ev)=={'3':67,'4':33}
assert set(byid)==set(tr[:40]) and all(len(r)==8 for r in byid.values())
assert {r['run_id']:r['trajectory_sha256'] for r in runs}=={r['run_id']:r['trajectory_sha256'] for r in scored}
train_b=get('TRAIN_ACTOR.json')
assert sha(train_b)=='0def093b6274353be53aadbba0f0a35a81f8eb87da0d1b818fa2fc0ddc7ba222'
assert [r['question_id'] for r in json.loads(train_b)]==tr
import csv
wrong_b=get('musique_wrong_answers.csv')
wrong=list(csv.DictReader(io.StringIO(wrong_b.decode('utf-8-sig'))))
assert len(wrong)==96 and {(r['question_id'],r['run_id']) for r in wrong}=={(r['question_id'],r['run_id']) for r in runs if outcome(r)=='W'}
excluded=allzero & {r['question_id'] for r in wrong}
eligible=[r for r in runs if r['question_id'] not in excluded and r['tool_counts'].get('search',0)>=3]
rng=random.Random(20261214)
# Sample without replacement within outcome strata, accepting whole draws by distinct ID and hop quota only.
pools={s:sorted([r for r in eligible if outcome(r)==s],key=lambda r:r['run_id']) for s in 'CWN'}
for attempt in range(1,100001):
    sample=[]
    for s,n in zip('CWN',(7,7,6)):
        opts=[r for r in pools[s] if r['question_id'] not in {v['question_id'] for v in sample}]
        for _ in range(n):
            if not opts: break
            q=rng.choice(sorted(set(r['question_id'] for r in opts)))
            sample.append(rng.choice([r for r in opts if r['question_id']==q]))
            opts=[r for r in opts if r['question_id']!=q]
    if len(sample)==20 and sum(r['question_id'].startswith('4hop') for r in sample)>=6:break
else:raise ValueError('no feasible sample')
rng.shuffle(sample)
ids={r['question_id'] for r in sample}
assert len(ids)==20 and ids<=set(tr) and ids.isdisjoint(excluded|set(ev))
assert Counter(outcome(r) for r in sample)=={'C':7,'W':7,'N':6}
print('selected',len(ids),'draw',attempt,'strata',Counter(outcome(r) for r in eligible),'pool',len({r['question_id'] for r in eligible}))
for r in sample:print(r['run_id'],outcome(r),r['tool_calls'],r['status'])
