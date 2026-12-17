"""Self-test: reuse V1 metadata and exercise a trailing filler on synthetic ids."""
import os,sys,json,tempfile
from pathlib import Path
from collections import defaultdict
import numpy as np
import check_b9
import torch
from types import SimpleNamespace
import b_export, wire_hook
def test():
    with tempfile.TemporaryDirectory(dir=Path(os.environ['OUT'])/'private') as folder:
        os.environ['GO2_CASE']=folder
        os.environ['OUT']=folder
        folder=Path(folder)
        p=Path(os.environ['P'])/'BATCH_CHECK_4B/private/GiV1'
        rows=json.loads((p/'rows.json').read_bytes())
        n=len(rows)
        t=dict(responses=torch.tensor([[5,248046,248044]]*n),
          response_mask=torch.tensor([[1,1,0]]*n),prompts=torch.ones(n,2),
          native_sample_lengths=torch.full((n,),2),old_log_probs=torch.zeros(n,3),
          rollout_log_probs=torch.tensor([[-.2,-.02,-1.]]*n))
        t['native_sample_ids']=t['responses'].clone()
        t['attention_mask']=torch.cat([t['prompts'],t['response_mask']],dim=-1)
        t['step_rewards']=torch.tensor([r['step_rewards'] for r in rows])
        t['token_level_scores']=torch.tensor([[0.,r['reward'],0.] for r in rows])
        t['token_level_rewards']=t['token_level_scores']
        v=[]
        for i in range(n):
            with np.load(p/f'{i}.npz') as d:v.append(d['advantages'][0])
        t['advantages']=t['returns']=torch.tensor(v)[:,None]*t['response_mask']
        m={k:[r[v] for r in rows] for k,v in dict(uid='uid',traj_uid='traj_uid',wire_round='rollout_round',anchor_obs='anchor_state',is_action_valid='action_valid',rewards='environment_reward',episode_rewards='episode_reward').items()}
        m["wire_round"]=[t+1 for t in m["wire_round"]]
        m["is_action_valid"]=np.asarray([np.bool_(v) for v in m["is_action_valid"]],dtype=object)
        wire_hook._anchor_groups=[r['anchor_group_uid'] for r in rows]
        class Batch(SimpleNamespace):
            def __len__(self):return n
        ids={};order=[]
        for r in rows:
            k=r['traj_uid'],r['rollout_round']
            if k in ids:order.append(-1)
            else:order.append(len(ids));ids[k]=1
        j=len(ids)
        for i in range(n):
            if order[i]==-1:order[i]=j;j+=1
        for name,log in [('gi-shape',dict(real=len(ids))),('gi-dp-order',dict(groups=[order])),('delta-pre-update',{})]:
            (folder/(name+'.jsonl')).write_text(json.dumps(dict(step=1,**log)))
        b=Batch(batch=t,non_tensor_batch=m)
        b_export.record(b,1)
        check_b9.check(folder,1,(32,8))
        r=json.loads((folder/'CHECK_B_1.json').read_bytes())
        assert r['mask_counts']['either']==0 and r['advantages']['max']<1e-6
        f=folder/'before-1/part-0000.npz'
        with np.load(f) as z: fields=dict(z)
        fields['response_mask'][0,-1]=1
        np.savez(f,**fields);check_b9.check(folder,1,(32,8))
        r=json.loads((folder/'CHECK_B_1.json').read_bytes())
        assert all(r['mask_counts'][k]==1 for k in ['pad','minus1','both','either','outside','after_eos'])
        print('OK old rows with synthetic boundaries, injected one sentinel caught')
test()
