from pathlib import Path
import json,os
import numpy as np
from collections import Counter
base=Path(os.environ["DATA"])
out=Path(os.environ["OUT"])
paths={"GRPO":base/"01-projection/GRPO-4B/attempt-1","CW":base/"cw-judge-d/CW-GRPO-4B/attempt-1","EG":base/"eg-d/EG-GRPO-4B/attempt-1","GiV1":Path(os.environ["w"])/"wiring227951/private/GiGPO-2"}
for k,p in paths.items():
    c=Counter();events=[]
    for f in sorted(p.glob('trajectory-*.json')):
        for r in json.loads(f.read_bytes())['rows']:
            t=r['tensors']; keep=np.array(t['response_mask'],bool)
            ids=np.asarray(t['responses']); pad=ids==248044
            lp=np.asarray(t.get('rollout_log_probs',t.get('sampled_inference_log_probs')))
            old=np.asarray(t['old_log_probs']); bad=(lp==-1)
            att=np.asarray(t['attention_mask'][-len(keep):],bool)
            post=np.r_[False,ids[:-1]==248046]
            c.update(rows=1,targets=int(keep.sum()))
            for key,mask in [('pad',pad),('sample_minus1',bad),('old_minus1',old==-1),('both',pad&bad),('either',pad|bad),('after_im_end',post),('attention_zero',~att)]:
                c[key]+=int((keep&mask).sum())
            for j in np.flatnonzero(keep&(pad|bad|(old==-1)|post|~att)):
                events.append(dict(row=r['batch_row'],idx=int(j),id=int(ids[j]),prev=int(ids[j-1]) if j else None,lp=float(lp[j]),old=float(old[j]),att=bool(att[j]),tail=not bool(keep[j+1:].any())))
    assert c['rows']==128
    print(k,c,events[:2],flush=True)
    (out/(k+'.json')).write_text(json.dumps(dict(counts=c,events=events),indent=1)+'\n')
