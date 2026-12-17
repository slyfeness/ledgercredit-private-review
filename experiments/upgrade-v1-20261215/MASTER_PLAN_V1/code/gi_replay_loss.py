from gi_loss import terms
from gi_adapter import weights
from omegaconf import OmegaConf
import torch,json
from pathlib import Path
cfg=OmegaConf.load("cases/fast/rmpad-now/GiGPO-4B/attempt-2/RESOLVED_CONFIG.yaml").actor_rollout_ref.actor
root=Path.cwd().parent/'wiring227951/private/GiGPO-2'
data=sorted([r for p in root.glob('trajectory-*.json') for r in json.loads(p.read_text())["rows"]],key=lambda r:r['batch_row'])
def tensor(k):return torch.tensor([r['tensors'][k] for r in data]).double()
m=tensor("response_mask")
a,old,ref=[tensor(k) for k in ['advantages','old_log_probs','ref_log_prob']]
def run(virt):
    x=old.detach().clone().requires_grad_()
    loss=0.
    for start in range(0,len(data),32):
        w=weights(m[start:start+32],128,fixed=True)
        for j in range(start,start+32,1 if virt else 16):
            sel=slice(j,j+(1 if virt else 16))
            t,_,_=terms(x[sel],old[sel],a[sel],m[sel],ref[sel],cfg)
            v=t*(w[j-start] if virt else 1/8)
            v.backward()
            loss+=v.item()
    return loss,x.grad
u,v=run(False),run(True)
res=dict(scope="WIRING_DUMP_V1 fixed logp inputs, dL/dlogp only, no actual optimizer training",
         rows=len(data),token_count=int(m.sum()),loss_true16=u[0],loss_virtual16=v[0],
         relative_grad_diff=float((u[1]-v[1]).norm()/u[1].norm()),
         cosine=float(torch.nn.functional.cosine_similarity(u[1].flatten(),v[1].flatten(),dim=0)))
print(res)
Path("staging/master_plan_v1/GI_LOSS_REPLAY.json").write_text(json.dumps(res,indent=2)+"\n")
