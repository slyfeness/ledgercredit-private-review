"""Two passes on identical prompts with no parameter update."""
import os,json,hashlib,collections
from pathlib import Path
import numpy as np

def output():
    return Path(os.environ['GO2_CASE'])

def record(s):
    hist=getattr(s,'_warm_bs',None)
    if hist:
        with (output()/('decode-'+str(os.getpid())+'.jsonl')).open('a') as f:
            f.write(json.dumps(dict(hist=hist))+'\n')
        hist.clear()

def finish(batch,step,clocks):
    root=output()
    g=batch.batch
    receipt=json.loads((root/'rollout-receipts.jsonl').read_text().splitlines()[-1])
    delta=json.loads((root/f'delta-{step}.json').read_text())
    assert delta['accepted'] and receipt['position']['misaligned_tokens']==0
    assert receipt['trajectories']==128 and receipt['native_ids']==receipt['matched_ids']==delta['generated']
    def arr(k):return g[k].detach().cpu().numpy()
    ids=arr('prompts')
    attn=arr('attention_mask')[:,:ids.shape[1]]
    mask=arr('response_mask').astype(bool)
    x=-g['old_log_probs'].detach().float().cpu().numpy().astype(float)
    hashes=[hashlib.sha256(v[m.astype(bool)].astype('<i8').tobytes()).hexdigest() for v,m in zip(ids,attn)]
    assert sorted(collections.Counter(hashes).values())==[8]*16
    sha=hashlib.sha256(''.join(sorted(hashes)).encode()).hexdigest()
    assert sha=='cf1ab7b11472aa25c4e833abb2eb51417d52d698247a1bc201e1d426d0b3167e'
    r=arr('responses')
    audits=batch.non_tensor_batch['sampled_rollout_audit'].tolist()
    stop=collections.Counter()
    for i,a in enumerate(audits):
        for b in a['rounds']:
            stop[int(r[i,b['offset']+b['sampled']-1])]+=1
    met={}
    for f in sorted(root.glob("mtp-*.jsonl")):
        used=0
        if step==2:
            used=json.loads((root/'warm-1.json').read_text())['ranks'][f.stem]['rounds']
        z=[json.loads(l) for l in f.read_text().splitlines()[used:]]
        met[f.stem]=dict(rounds=len(z),**{k:sum(i.get(k,0) for i in z) for k in ('spec_accept_token_num','spec_draft_token_num','spec_verify_ct','completion_tokens')})
    if os.environ['GO2_FAST_MTP']=='1':
        assert sum(i['completion_tokens'] for i in met.values())==delta['generated']
    st=dict(receipt=receipt,old_s=clocks['old_log_prob'],prompt_sha=sha,
        ends=stop,nll_token=float(x[mask].mean()),nll_trajectory=float(np.mean([v[m].mean() for v,m in zip(x,mask)])),
        length_mean=float(mask.sum(1).mean()),length_p95=float(np.quantile(mask.sum(1),.95)),
        delta={k:delta[k] for k in ('mean','p95','max')},ranks=met)
    (root/f'warm-{step}.json').write_text(json.dumps(st,allow_nan=False))
    if step==2:
        (root/'DUMP_DONE.json').write_text(json.dumps(dict(passes=2,updates=0)))
