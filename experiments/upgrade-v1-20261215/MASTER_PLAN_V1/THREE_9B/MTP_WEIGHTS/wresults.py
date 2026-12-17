"""Summarize the first synchronization, sample and teacher-forced policy recomputation.
Use the same aggregation and private run roots as ../mtpanalysis.py.
"""
import sys,json,os,shutil,hashlib
from pathlib import Path
y=Path(os.environ['OUT'])
case_name='cycle-mtp-fix'+sys.argv[1]
c=Path(os.environ['DATA'])/case_name/'GRPO-4B/attempt-1'
dest=y/'MTP_WEIGHTS'
dest.mkdir(exist_ok=True)
def get(f):return json.loads(f.read_bytes())
def rows(f):return [json.loads(l) for l in f.read_text().splitlines()]
orig=get(y/'private/weight_audit1/disk.json')
disk=orig['checkpoint']
e=orig['embed_slice']['sha256']
docs=[]
for i,f in enumerate(sorted(c.glob('draft-*.jsonl'))):
    snaps=rows(f)
    charges=rows(c/f.name.replace('draft-','restore-'))
    assert len(charges)==1
    assert [s['phase'] for s in snaps]==['loaded','before_restore','restored','after_sync']
    summary=[]
    for rec in snaps:
        diff=sorted(k for k,x in disk.items() if x['sha256']!=rec['tensors'][k]['sha256'])
        if rec['phase']!='before_restore':assert not diff
        assert all(rec['shared'].values())
        summary.append(dict(phase=rec['phase'],equal=len(disk)-len(diff),different=diff,updates=rec['updates'],
               private_digests={k:x['sha256'] for k,x in rec['tensors'].items()},fc_norm=rec['tensors']['fc.weight']['norm'],
               shared_embed_sample=rec['embed_slice']['sha256']==e,shared_head_sample=rec['head_slice']['sha256']==e))
    assert summary[-1]['shared_embed_sample'] and summary[-1]['shared_head_sample']
    docs.append(dict(worker_index=i,snapshots=summary,copy=charges[0]))
assert len(docs)==4
actors=[rows(a) for a in sorted(c.glob('actor-*.jsonl'))]
assert len(actors)==4 and all(len(items)==1 and not items[0]['names'] for items in actors)
ns={}
exec((y/'mtpanalysis.py').read_text().split('if __name__')[0],ns)
names=['01-projection','cycle-mtp-off','cycle-mtp-on3',case_name]
batch=[ns['read'](k) for k in names]
agg=[b['agg'] for b in batch]
assert len(set(b['prompt_multiset_sha256'] for b in agg))==1
assert all(b['sampling']==agg[0]['sampling'] for b in agg)
distances={names[i]+' vs '+names[k]:{field:ns['ks'](batch[i][field],batch[k][field]) for field in ('counts','turnlens','nll','allnll')} for i,k in [(0,1),(0,3),(1,3),(2,3)]}
mtp=agg[-1]['mtp']
assert mtp['completion_tokens']==agg[-1]['receipt']['native_ids']
l0=1+mtp['spec_accept_token_num']/mtp['spec_verify_ct']
scenarios=[dict(assumed_relative_drop=x,draft_acceptance=(1-x)*mtp['acceptance'],expected_output_per_verify=1+(1-x)*(l0-1),decode_only_relative_to_initial=(1+(1-x)*(l0-1))/l0) for x in [0,.10,.25,.50]]
import re,datetime
first_log_gaps={}
for name in names:
    raw=(Path(os.environ['DATA'])/name/'GRPO-4B/attempt-1/train.raw').read_text(errors='replace')
    stamps=[datetime.datetime.fromisoformat(re.search(r'\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\] '+tag+' batch,',raw)[1]) for tag in ['Prefill','Decode']]
    first_log_gaps[name]=(stamps[1]-stamps[0]).total_seconds()
ranks={}
for f in sorted(c.glob('mtp-*.jsonl')):
    rr=rows(f)
    sums={key:sum(r.get(key,0) for r in rr) for key in ('spec_draft_token_num','spec_accept_token_num','spec_verify_ct','completion_tokens')}
    ranks[f.stem]=dict(**sums,rounds=len(rr),acceptance=sums['spec_accept_token_num']/sums['spec_draft_token_num'],seconds_first_to_last=max(r['epoch'] for r in rr)-min(r['epoch'] for r in rr))
peaks={}
for name in names:
    a=get(Path(os.environ['DATA'])/name/'GRPO-4B/attempt-1/delta-1.json')
    peaks[name]=[{k:t[k] for k in ('batch_index','round','pos','distance','delta')} for t in a['top20']]
from numpy import array,quantile,argmax
by_round={}
for name in names:
    row=peaks[name][0]['batch_index']
    r=ns['loads']((Path(os.environ['DATA'])/name/'GRPO-4B/attempt-1'/('trajectory-%03d.json'%(row+1))).read_bytes())['rows'][0]
    assert r['batch_row']==row
    ts=r['tensors']
    x=abs(array(ts['old_log_probs'])-array(ts['sampled_inference_log_probs']))
    runs=r['assistant_mask_runs']
    by_round[name]=[dict(batch_index=row,round=i+1,tokens=len(x[a:b]),mean=float(x[a:b].mean()),p95=float(quantile(x[a:b],.95)),max=float(x[a:b].max()),argmax=int(argmax(x[a:b]))) for i,(a,b) in enumerate(runs)]
    assert abs(max(v['max'] for v in by_round[name])-peaks[name][0]['delta'])<1e-5
data=dict(controller=get(c/'STATUS.json'),export=get(c/'DUMP_DONE.json'),round_means=get(y/"private/rounds_w.json"),peak_trajectory=by_round,top20=peaks,first_prefill_to_first_decode_log_s=first_log_gaps,replicas=ranks,step=(c/'STEP').read_text().strip(),weights=docs,actors=actors,measurements=agg,ks=distances,hypothetical_not_measured=scenarios)
print([[(s['phase'],s['equal'],s['updates']) for s in w['snapshots']] for w in docs],[w['copy'] for w in docs])
print(agg[-1]);print(distances);print(scenarios)
(dest/'RETEST.json').write_text(json.dumps(data,indent=1,allow_nan=False)+'\n')
shutil.copyfile(__file__,dest/'wresults.py')
shutil.copyfile(y.parent/'code/wdis.py',dest/'wdis.py')
with (y/'additions.txt').open('a') as f:f.writelines('MTP_WEIGHTS/'+name+'\n' for name in ['RETEST.json','wdis.py','wresults.py','install_overlay.py'])
