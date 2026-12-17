"""Public summaries only. All trajectory and token-level data remain private."""
from pathlib import Path
import os,hashlib,json,yaml
p=Path(os.environ['T'])
w=Path(os.environ['w'])
j=Path(os.environ['j'])
base=j/'cases/fast/master-v1/bench'
data={}
def load(d):
    r=json.loads((d/'rollout-receipts.jsonl').read_text().splitlines()[0])
    delta=json.loads((d/'delta-1.json').read_bytes())
    config=yaml.safe_load((d/'RESOLVED_CONFIG.yaml').read_text())
    env=config['actor_rollout_ref']['rollout']
    keys=['temperature','top_p','top_k','presence_penalty','max_model_len','n','gpu_memory_utilization']
    row=dict(step=(d/'STEP').read_text().strip(),rollout=r,shape=config['data']['train_batch_size'],
        sampling={k:env.get(k) for k in keys},algo=config['algorithm']['adv_estimator'],
        status=json.loads((d/'STATUS.json').read_text())['status'])
    row['metrics']={k:delta[k] for k in ('generated','mean','p95','max','accepted')}
    if 'eg_comparison' in delta:row['paired']=delta['eg_comparison']
    log=(d/'train.raw').read_text()
    row['backend']={k:v in log for k,v in [('flashinfer',"sampling_backend='flashinfer'"),('no_overlap','disable_overlap_schedule=True'),('rl_target_none','rl_on_policy_target=None'),('no_update_marker','CW_POSPAD_PREFLIGHT_PASS_NO_UPDATE')]}
    assert r['native_ids']==r['matched_ids']==delta['generated'] and not r['position']['misaligned_tokens']
    return row
for k in ('GRPO','CW-GRPO','EG-GRPO'):
    d=base/'01-projection'/(k+'-4B')/('attempt-3' if k=='CW-GRPO' else 'attempt-1')
    data[k]=load(d)
for k in ('neutral','presence'):
    d=sorted((base/('eg-audit-'+k)/'gate/EG-GRPO-4B').glob('attempt-*'))[-1]
    if (d/'STATUS.json').exists() and (d/'delta-1.json').exists():
        data[k]=load(d)
        assert data[k]['rollout']['trajectories']==8 and not (d/'eg-outcome-1.json').exists() and not (d/'metrics.jsonl').exists()
        print(k,data[k]['metrics'],data[k]['backend'])
sources={}
for f in ['managers/schedule_batch.py','layers/sampler.py','model_executor/model_runner.py','sampling/sampling_batch_info.py','sampling/penaltylib/presence_penalty.py']:
    files=[w/loc/'sglang/srt'/f for loc in ['cwsite','cw/lib/python3.11/site-packages']]
    assert files[0].read_bytes()==files[1].read_bytes()
    sources['sglang/srt/'+f]=hashlib.sha256(files[0].read_bytes()).hexdigest()
sources['flashinfer/sampling.py']=hashlib.sha256((w/'cwkern/flashinfer/sampling.py').read_bytes()).hexdigest()
data['source_sha256']=sources
print('historical:',[(k,data[k]['metrics']) for k in ('GRPO','CW-GRPO','EG-GRPO')])
(p/'STATS.json').write_text(json.dumps(data,indent=2)+'\n')
