from pathlib import Path
import os,numpy as np,json
try: from orjson import loads
except ImportError: from json import loads
result={}
for name in ['01-projection','cycle-mtp-off','cycle-mtp-on3','cycle-mtp-fix1']:
    runs=[]
    for f in sorted((Path(os.environ['DATA'])/name/'GRPO-4B/attempt-1').glob('trajectory-*.json')):
        r=loads(f.read_bytes())['rows'][0]
        ts=r['tensors']
        x=abs(np.asarray(ts['old_log_probs'])-np.asarray(ts['sampled_inference_log_probs']))
        for i,(a,b) in enumerate(r['assistant_mask_runs']):
            v=x[a:b]
            runs.append([float(v.mean()),int(r['batch_row']),i+1,len(v),float(v.max()),float(np.quantile(v,.95))])
    result[name]=dict(rounds=len(runs),round_mean_q50_q95_q99_max=list(np.quantile([v[0] for v in runs],[.5,.95,.99,1])),top5_by_mean=sorted(runs,reverse=True)[:5])
    print(name,result[name]['round_mean_q50_q95_q99_max'],result[name]['top5_by_mean'][:2])
(Path(os.environ['OUT'])/'private/rounds_w.json').write_text(json.dumps(result))
