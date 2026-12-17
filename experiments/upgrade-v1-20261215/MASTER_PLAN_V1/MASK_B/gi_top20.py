"""Export a small, per-update diagnostic without storing text or reference answers."""
import torch

def top20(batch,step):
    t,m=batch.batch,batch.non_tensor_batch
    mask=t['response_mask'].bool()
    ids=t['responses']
    d=(t['rollout_log_probs'].double()-t['old_log_probs'].double()).abs()
    d.masked_fill_(~mask,-torch.inf)
    top=torch.topk(d.flatten(),min(20,int(mask.sum()))).indices.tolist()
    output=[]
    # Repeated copies have the same trajectory label. Wires use one-based environment turns.
    names={}
    for q in m['traj_uid']:
        names.setdefault(str(q),len(names)+1)
    for idx in top:
        i,j=divmod(idx,ids.size(1))
        output.append(dict(train_step=int(step),row=i,trajectory=names[str(m['traj_uid'][i])],turn=int(m['wire_round'][i]),
                           trajectory_uid=str(m['traj_uid'][i]),response_index=j,
                           position=int(t['attention_mask'][i,:t['prompts'].size(1)].sum())+j,
                           token_id=int(ids[i,j]),rollout=float(t['rollout_log_probs'][i,j]),old=float(t['old_log_probs'][i,j]),
                           absolute=float(d[i,j])))
    return output
if __name__=='__main__':
    from types import SimpleNamespace as N
    a=torch.arange(30,dtype=torch.float32).reshape(3,10)
    mask=torch.tensor([[1]*10,[1]*9+[0],[1]*5+[0]*5])
    b=N(batch=dict(response_mask=mask,responses=a,rollout_log_probs=a,old_log_probs=torch.zeros_like(a),prompts=a[:,:3],attention_mask=torch.cat((torch.ones(3,3),mask),1)),
        non_tensor_batch=dict(traj_uid=['a','a','b'],wire_round=[1,2,1]))
    result=top20(b,1)
    assert [r['token_id'] for r in result]==sorted(a[mask.bool()].int().tolist(),reverse=True)[:20]
    assert result[0]['position']==7 and result[0]['response_index']==4 and result[0]['trajectory']==2
    print('PASS: generated only, per-turn indices, trajectory ids and valid position')
