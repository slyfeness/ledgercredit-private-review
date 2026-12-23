"""Snapshots before update, no mutation. Content and tensors stay private."""
from pathlib import Path
import torch,os,json
import numpy as np

def dump(batch,config,step):
    import wire_hook
    root=Path(os.environ['GO2_CASE'])/f'before-{step}'
    root.mkdir(mode=0o700)
    t,m=batch.batch,batch.non_tensor_batch
    keys="input_ids responses response_mask attention_mask advantages returns position_ids round_last_token_mask token_level_rewards token_level_scores old_log_probs ref_log_prob sampled_inference_log_probs eg_sampling_mask".split()
    for lo in range(0,len(batch),8):
        part={k:t[k][lo:lo+8].detach().cpu() for k in keys if k in t}
        np.savez(root/f'tokens-{lo:03d}.npz',**{k:(v.float() if v.dtype==torch.bfloat16 else v).numpy() for k,v in part.items()})
    def conv(x):
        if isinstance(x,np.generic):return x.item()
        return wire_hook.jsonable(x)
    def pick(i,k):return wire_hook.pick(m,i,k)
    meta=[]
    for i in range(len(batch)):
        info=pick(i,"metadata") or {}
        qid=info.get("id")
        if not qid:
            index=(pick(i,"extra_info") or {}).get("index")
            if index is not None:
                qid=wire_hook._qid_by_dataset_index(str(config.data.train_files)).get(index)
        message=pick(i,'messages')
        if isinstance(message,dict):message=message['messages']
        row=dict(uid=str(pick(i,"uid")),qid=qid,judge_results=pick(i,'judge_results'),
                 audit=pick(i,'sampled_rollout_audit'),answer_reward=pick(i,'answer_reward'),eg=pick(i,'eg_annotation'))
        meta.append(row)
        if os.environ["GO2_MODE"]=="EG-GRPO" and step==1:
            (root/f"trajectory-{i+1:03d}.json").write_text(json.dumps(dict(rows=[dict(qid=qid,messages=message)]),default=conv,ensure_ascii=False))
    (root/'meta.json').write_text(json.dumps(meta,default=conv,ensure_ascii=False))
    (root/'DONE').write_text(str(len(batch)))
