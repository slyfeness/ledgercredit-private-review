"""First pass historical controls use SGLang's periodic decode-only log."""
from pathlib import Path
import os,json,collections,re
import numpy as np
y=Path(os.environ['OUT'])
src=Path(os.environ['DATA'])
def stats(vals):
    return dict(mean=float(np.mean(vals)),median=float(np.median(vals)),p95=float(np.quantile(vals,.95)),iterations=len(vals),hist=dict(sorted(collections.Counter(vals).items())))
def controls():
    out=[]
    for name in ('01-projection','cycle-mtp-off'):
        raw=(src/name/'GRPO-4B/attempt-1'/'train.raw').read_text(errors='replace')
        assert 'decode_log_interval=40' in raw
        v=json.loads((y/'private'/('probe-'+name+'.json')).read_bytes())['agg']
        selected=raw.split("QWEN35_SAMPLED_ROLLOUT_AUDIT")[0]
        vals=list(map(int,re.findall(r'Decode batch, #running-req: (\d+)',selected)))
        print(name,len(vals),sum(vals)*40,v['receipt']['native_ids'],np.mean(vals),np.median(vals),max(vals))
        out.append(dict(agg=v,periodic=stats(vals)))
    return out
if __name__=='__main__':controls()
