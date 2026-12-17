from pathlib import Path
import json,os
base=Path(os.environ["DATA"])
out=Path(os.environ["OUT"])
paths={"GRPO":base/"01-projection/GRPO-4B/attempt-1","CW":base/"cw-judge-d/CW-GRPO-4B/attempt-1","EG":base/"eg-d/EG-GRPO-4B/attempt-1","GiV1":Path(os.environ["w"])/"wiring227951/private/GiGPO-2"}
import numpy as np, hashlib
from tokenizers import Tokenizer
import yaml
from collections import Counter
model=yaml.safe_load((paths["CW"]/"RESOLVED_CONFIG.yaml").read_bytes())["actor_rollout_ref"]["model"]["path"]
tok=Tokenizer.from_file(str(Path(model)/'tokenizer.json'))
def ids(s):return tok.encode(s,add_special_tokens=False).ids
pre=ids('<|im_start|>assistant\n<think>\n')
empty=ids('<|im_start|>assistant\n<think>\n\n</think>\n\n')
op,cl=[tok.token_to_id(x) for x in ('<think>','</think>')]
def digest(b):return hashlib.sha256(b).hexdigest()
for k,p in paths.items():
    temp=out/'private'/k
    temp.mkdir(exist_ok=True)
    rows=[];turns=[];hashes={}
    for f in sorted(p.glob('trajectory-*.json')):
        data=f.read_bytes()
        hashes[f.name]=digest(data)
        for r in json.loads(data)['rows']:
            ts=r['tensors']
            mask=np.asarray(ts['response_mask'],bool)
            bounds=np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2).tolist()
            assert bounds==r['assistant_mask_runs']
            a=r['batch_row']
            q={name:r.get(name) for name in ('uid','traj_uid','batch_row','judge_p','eg_annotation','eg_step_scores','episode_reward','environment_reward','action_valid','rollout_round','anchor_state','anchor_group_uid','em_score','native_round_last_token_indices')}
            q['bounds']=bounds
            if k=="GiV1":q['step_rewards']=ts['step_rewards']
            q['reward']=sum(ts['token_level_rewards'])
            q['score']=sum(ts['token_level_scores'])
            rows.append(q)
            np.savez(temp/f'{a}.npz',**{key:np.asarray(ts[key]) for key in ['response_mask','advantages','returns','responses']})
            if k=='GiV1':continue
            full=ts['input_ids']
            assert ts['responses']==full[len(ts['prompts']):]
            for i,(start,end) in enumerate(bounds,1):
                j=start+len(ts['prompts'])
                t=full[j:j+end-start]
                flag='thinking' if full[j-len(pre):j]==pre else 'empty_prefill' if full[j-len(empty):j]==empty else 'other'
                closed=t.index(cl) if cl in t else None
                length=len(t) if closed is None else closed
                turns.append(dict(row=a,turn=i,prefix=flag,generated=len(t),close=closed,opens=t.count(op),closes=t.count(cl),think_length=length,blank=not tok.decode(t[:length],skip_special_tokens=False).strip()))
    assert len(rows)==128
    assert sorted(x['batch_row'] for x in rows)==list(range(128))
    (temp/'rows.json').write_text(json.dumps(sorted(rows,key=lambda r:r['batch_row'])))
    (out/(k+'_HASH.json')).write_text(json.dumps(hashes,indent=1)+'\n')
    if turns:(out/(k+'_THINK.json')).write_text(json.dumps(turns)+'\n')
    print(k,len(rows),len(turns),Counter(t['prefix'] for t in turns),Counter(t['closes'] for t in turns),flush=True)
