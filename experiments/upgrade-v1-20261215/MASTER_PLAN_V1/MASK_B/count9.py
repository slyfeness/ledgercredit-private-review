import hashlib,json,os,sys,datetime
from pathlib import Path
from collections import Counter
import numpy as np
out=Path(os.environ["OUT"])
case=Path(sys.argv[1])
def lines(f):return list(map(json.loads,(case/f).read_text().splitlines()))
def read(f):return json.loads((out/f).read_bytes())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def digest(p):
 with p.open('rb') as f:
    h=hashlib.sha256()
    while block:=f.read(2**20):h.update(block)
    return h.hexdigest()
def epoch(s):return datetime.datetime.strptime(s,'%Y/%m/%d %H:%M:%S.%f').replace(tzinfo=datetime.timezone.utc).timestamp()
def get_step(j):
    m=lines('metrics.jsonl')[j-1];t=m['timings']
    a=lines('rollout-receipts.jsonl')[j-1];b=read(f'CHECK_B_{j}.json')
    proof=case/f'before-{j}'
    assert a['matched_ids']==a['native_ids']==m['matched_ids']==b['mask_counts']['mask']
    assert a['position']['misaligned_tokens']==0
    cfg=lines('gi-shape.jsonl')[j-1]
    acc=[lines(f'gi-accumulation-{r}.jsonl')[j-1] for r in range(4)]
    for rank,h in enumerate(acc):
        assert h['rank']==rank and h['rows']==cfg['per_rank'] and h['denominator']==(h['rows']+15)//16
    p=json.loads((proof/'rows.json').read_bytes())
    order=sum(lines('gi-dp-order.jsonl')[j-1]['groups'],[])
    orig=[i for i,n in enumerate(order) if n<cfg['real']]
    ps=[p['prompt_lengths'][i] for i in orig]
    e=m['epoch']
    peaks=Counter()
    for line in (case/'gpu.csv').read_text().splitlines():
        if line.count(',')!=2:continue
        stamp,gpu,val=map(str.strip,line.split(','))
        if val.isdigit() and e-t['step']<=epoch(stamp)<=e:peaks[gpu]=max(peaks[gpu],int(val))
    top=json.loads((proof/'top20.json').read_bytes())
    for row in top:row.pop('trajectory_uid',None)
    assert abs(top[0]['absolute']-b['delta']['max'])<1e-10
    save(out/f'TOP20_{j}.json',top)
    return dict(step=j,shape=cfg,accumulation=acc,peak_MiB=peaks,checkA=a,metrics=m,
        prompt=dict(n=len(ps),median=float(np.median(ps)),p95=float(np.percentile(ps,95)),maximum=max(ps),long=sum(x>4096 for x in ps)),
        top20_distinct_traj=len(set(r['trajectory'] for r in top)),top20_turns=Counter(r['turn'] for r in top),
        raw_sha256={f.name:digest(f) for f in proof.iterdir() if f.is_file() and f.name!='CHECKED'})
z=[get_step(i) for i in (1,2)]
save(out/'RUN_9B.json',dict(slurm=(case/'STEP').read_text().strip(),config_sha256=digest(case/'RESOLVED_CONFIG.yaml'),steps=z))
print([(r['step'],r['shape']['real'],r['metrics']['timings']['step'],r['peak_MiB'],r['prompt']) for r in z])
