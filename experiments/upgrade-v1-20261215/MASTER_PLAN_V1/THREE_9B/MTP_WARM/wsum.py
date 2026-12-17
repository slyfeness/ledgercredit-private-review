"""Two consecutive real GRPO first-policy probes. No training or Judge."""
from wmbase import *
import sys, shutil,hashlib
case=src/('cycle-mtp-fixwarm'+sys.argv[1])/'GRPO-4B/attempt-1'
target=y/'MTP_WARM'
target.mkdir(exist_ok=True)
def read(path):return json.loads(path.read_bytes())
def ls(f):return [json.loads(l) for l in f.read_bytes().splitlines()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=controls()
def stage_cfg(q,idx):
    item=ls(q/'phase-receipts.jsonl')[idx]['timings']
    return {k:item[k] for k in ['gen','generate_sequences','generation_timing/max','generation_timing/min','old_log_prob']}
for v in old:
    v['timing']=stage_cfg(src/v['agg']['batch']/'GRPO-4B/attempt-1',0)
fail=src/'cycle-mtp-fixwarm1/GRPO-4B/attempt-1'
before=dict(status=read(fail/'STATUS.json'),first=read(fail/'warm-1.json'),timing=stage_cfg(fail,0),where='torch_memory_saver.cpp cu_mem_create during second wake after actor sync, before KV resume completed')
before['oom_workers']=(fail/'train.raw').read_text(errors='replace').count('[torch_memory_saver.cpp] CUresult error: 2 (out of memory)')
before['snapshots']=[{q['phase']:q['updates'] for q in ls(f)} for f in sorted(fail.glob('draft-*'))]
before['memory_MiB']={}
for stamp in ('20:14:13','20:18:23'):
    lines=[v.split(',') for v in (fail/'gpu-process.csv').read_text().splitlines() if stamp in v]
    before['memory_MiB'][stamp]=[int(l[-1]) for l in lines]

assert read(case/'DUMP_DONE.json')==dict(passes=2,updates=0)
assert not list(case.glob('real-update-mini*'))
assert len(ls(case/'rollout-receipts.jsonl'))==2
disk=read(y/'private/weight_audit1/disk.json')['checkpoint']
checks=[]
decs=[]
for i,f in enumerate(sorted(case.glob('draft-*.jsonl'))):
    snaps=ls(f)
    assert [s['phase'] for s in snaps]==['loaded']+1*['before_restore','restored','after_sync']
    ok=[]
    for s in snaps:
        match=sum(s['tensors'][k]['sha256']==v['sha256'] for k,v in disk.items())
        if s['phase']!='before_restore':assert match==len(disk)==12
        assert all(s['shared'].values())
        ok.append(dict(phase=s['phase'],matches=match,pushes=s['updates']))
    checks.append(dict(worker=i,events=ok,restore=ls(case/f.name.replace('draft-','restore-'))))
    hist=ls(case/f.name.replace('draft-','decode-'))
    assert len(hist)==2
    decs.append(hist)
assert len(checks)==4
runs=[]
for j in range(2):
    z=read(case/('warm-%d.json'%(j+1)))
    r=z['receipt']
    assert all(v['agg']['prompt_multiset_sha256']==z['prompt_sha'] for v in old)
    gen=r['native_ids']
    assert r['matched_ids']==gen and r['position']['misaligned_tokens']==0
    d=z['delta']
    assert d['mean']<=.03 and d['p95']<=.15
    assert sum(z['ends'].values())==r['calls']
    per=[]
    all_batches=[]
    for h in decs:
        vals=[int(k) for k,n in h[j]['hist'].items() for _ in range(n)]
        per.append(stats(vals))
        all_batches+=vals
    z['timing']=stage_cfg(case,j)
    z['decode']=stats(all_batches)
    z['per_worker']=per
    z['active_sum']=sum(all_batches)
    z['fraction_le_8']=float(np.mean(np.array(all_batches)<=8))
    z['fraction_32']=float(np.mean(np.array(all_batches)==32))
    z['tps']=gen/r['rollout_wall_s']
    totals={k:sum(v[k] for v in z['ranks'].values()) for k in ('spec_verify_ct','spec_draft_token_num','spec_accept_token_num','completion_tokens')}
    assert gen==totals['completion_tokens']
    z['spec']=dict(**totals,acceptance=totals['spec_accept_token_num']/totals['spec_draft_token_num'],length=gen/totals['spec_verify_ct'])
    z['peaks']=[{k:v[k] for k in ('batch_index','round','pos','distance','delta')} for v in read(case/('delta-%d.json'%(j+1)))['top20']]
    runs.append(z)
comparison=[]
for v in old:
    a=v['agg']
    ratio=runs[1]['tps']/a['tps']
    ms=a['receipt']['rollout_wall_s']
    sec=runs[1]['receipt']['rollout_wall_s']
    comparison.append(dict(vs=a['batch'],speed_ratio=ms/sec,tps_ratio=ratio,saved_s=ms-sec,saved_s_equal_tokens=runs[1]['receipt']['native_ids']/a['tps']-sec))
source=y/'private'/('weight_restorewarm'+sys.argv[1])
fnames=['sglang/srt/managers/scheduler.py','sglang/srt/managers/scheduler_update_weights_mixin.py','verl/trainer/ppo/ray_trainer.py','verl/workers/rollout/sglang_rollout/sglang_rollout.py','wfix.py','therm.py']
timeline=[]
for line in (case/'train.raw').read_text(errors='replace').splitlines():
    hit=re.search(r'\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\] (Prefill batch,|Decode batch,|Cache flushed successfully!)',line)
    if not hit: continue
    stamp,event=hit.groups()
    if event.startswith('Prefill') and (not timeline or 'flush' in timeline[-1]):timeline.append(dict(prefill=stamp))
    if not timeline:continue
    if event.startswith('Decode'):timeline[-1].setdefault('decode',stamp)
    if event.startswith('Cache'):timeline[-1].setdefault('flush',stamp)
dump=dict(timeline=timeline,prior_attempt=before,step=(case/'STEP').read_text().strip(),inputs=read(case/'DUMP_DONE.json'),source_sha={k:sha(source/k) for k in fnames},control=old,weight_check=checks,runs=runs,comparison=comparison)
(target/'STATS.json').write_text(json.dumps(dump,indent=1,allow_nan=False)+'\n')
for name in ['therm.py','warmbuild.py','pair.py','wmbase.py','wsum.py']:
    shutil.copyfile(y.parent/'code'/name,target/name)
print('comparisons',comparison)
