import json,os,time
from pathlib import Path
import numpy as np
import torch

def record(batch,step):
    import wire_hook
    from gi_top20 import top20
    path=Path(os.environ['GO2_CASE'])/f"before-{step}"
    path.mkdir(mode=0o700)
    t,m=batch.batch,batch.non_tensor_batch
    meta={k:wire_hook.jsonable(m[k]) for k in ('uid','traj_uid','wire_round','anchor_obs','is_action_valid','rewards','episode_rewards')}
    meta['groups']=wire_hook.jsonable(wire_hook._anchor_groups)
    meta['prompt_lengths']=t['attention_mask'][:,:t['prompts'].shape[1]].sum(1).cpu().tolist()
    # ndarray(dtype=object).tolist() retains nested numpy scalars.
    import pickle
    with (path/'metadata.pkl').open('wb') as f: pickle.dump(meta,f)
    def scalar(obj):
        if isinstance(obj,np.generic):return obj.item()
        return wire_hook.jsonable(obj)
    (path/'rows.json').write_text(json.dumps(meta,ensure_ascii=False,default=scalar))
    (path/'top20.json').write_text(json.dumps(top20(batch,step),indent=1,default=scalar))
    keys='native_sample_lengths native_sample_ids responses response_mask token_level_scores token_level_rewards advantages returns step_rewards old_log_probs rollout_log_probs'.split()
    for i in range(0,len(batch),32):
        part={k:t[k][i:i+32].detach().cpu() for k in keys}
        part['attention']=t['attention_mask'][i:i+32,-t['responses'].shape[1]:].cpu()
        np.savez(path/f'part-{i:04}.npz',**{k:(v.float() if v.dtype==torch.bfloat16 else v).numpy() for k,v in part.items()})
    (path/'DONE').write_text(str(len(batch)))

def wait_check():
    path=Path(os.environ['GO2_CASE'])/'before-1'
    while not (path/'CHECKED').is_file():
        if (path/'STOP').exists(): raise ArithmeticError('GiGPO B validation stopped')
        time.sleep(3)
