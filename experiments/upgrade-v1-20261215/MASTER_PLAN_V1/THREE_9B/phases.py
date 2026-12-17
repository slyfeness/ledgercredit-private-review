"""Read only aggregate memory samples and response lengths. All phases are UTC."""
from pathlib import Path
from collections import Counter
import re,datetime as dt,os,json,numpy as np
d=Path(os.environ['DATA']);y=Path(os.environ['OUT'])
def lines(p):return list(map(json.loads,p.open()))
def measure(k):
    m=lines(k/'metrics.jsonl')[1]; t=m['timings'];end=m['epoch'];start=end-t['step']
    pts=[]
    for line in (k/'gpu.csv').read_text().splitlines():
        if line.count(',')!=2:continue
        a,g,u=map(str.strip,line.split(','))
        value=dt.datetime.strptime(a,'%Y/%m/%d %H:%M:%S.%f').replace(tzinfo=dt.timezone.utc).timestamp()
        if start<=value<=end:pts.append((value,int(g),int(u)))
    def peak(a,b):
        return [max((u for p,g,u in pts if a<=p<=b and g==h), default=None) for h in [1,2,3,7]]
    left=start+t.get('retrieval_index_load',0)
    phases={'step':peak(start,end),'update':peak(end-t['update_actor'],end),'sample':peak(left,left+t['gen'])}
    if (k/'phase-receipts.jsonl').is_file():
        for r in lines(k/'phase-receipts.jsonl'):
            if r['step']==2 and (r['phase']=='old_policy' or (r['phase']=='reference' and 'ref' in t)):
                phases[r['phase']]=peak(r['epoch']-t['old_log_prob' if r['phase']=='old_policy' else 'ref'],r['epoch'])
    s=k/'before-2'
    live=[];parts=[]
    for name in sorted(s.glob('*.npz')):
        with np.load(name) as z:
            if 'attention_mask' in z:live.extend(z['attention_mask'].sum(-1).tolist())
            elif 'native_sample_lengths' in z:parts.extend(z['native_sample_lengths'].tolist())
    if parts:
        q=json.loads((s/'rows.json').read_text())['prompt_lengths']
        assert len(q)==len(parts)
        live=[int(a)+int(b) for a,b in zip(q,parts)]
    length=None
    if live:length=dict(rows=len(live),mean=float(np.mean(live)),maximum=max(live),hypothetical_double_over=sum(2*l>65536 for l in live))
    torch={}
    for key in ('allocated','reserved'):
        v=re.findall(r'perf/max_memory_'+key+r'_gb:(?:np.float64\()?([0-9.]+)',(k/'train.raw').read_text(errors='ignore'))
        if v:torch[key]=float(v[-1])
    raw=(k/'train.raw').read_text(errors='replace')
    usage={}
    for pattern in ('full token usage','mamba usage','#queue-req','#running-req'):
        nums=list(map(float,re.findall(pattern+r': ([0-9.]+)',raw)))
        if nums:usage[pattern]=dict(n=len(nums),peak=max(nums),p95=float(np.percentile(nums,95)))
    usage['retracted_lines']=len(re.findall(r'Retract requests',raw,re.I))
    return dict(usage=usage,torch_gib=torch,peak_mib=phases,seconds=t,length=length,generated=m['generated_tokens'],calls=m['call_count'])
cases={'GRPO-9B':'three9/GRPO-9B/attempt-1','GiGPO-9B':'gi-b9/GiGPO-9B/attempt-2','GRPO-4B':'01-projection/GRPO-4B/attempt-1','GiGPO-4B':'gi-55536/GiGPO-4B/attempt-2'}
for tag,name in [('eg','EG-GRPO'),('cw','CW-GRPO')]:
    for size in [4,9]:
        key=f'{name}-{size}B'
        cases[key]='cycle-'+tag+str(size)+('r' if tag=='eg' and size==9 else '')+'/'+key+'/attempt-1'
doc={}
for name,rel in cases.items():
    r=measure(d/rel)
    doc[name]=r
    print(name, [v.get('peak') if type(v)==dict else v for v in r['usage'].values()])
(y/'PHASES.json').write_text(json.dumps(doc,indent=1)+'\n')
