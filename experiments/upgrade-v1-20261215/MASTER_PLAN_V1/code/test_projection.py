from head_adapter import install_head,score_rows
import torch,os,copy,json
from torch import nn
torch.manual_seed(20261217)
from torch.nn.functional import log_softmax
def lp(z,y,**kw):return log_softmax(z.float(),-1).gather(-1,y[...,None]).squeeze(-1)
def ent(z):return -(z.float().softmax(-1)*z.float().log_softmax(-1)).sum(-1)
def check(dtype):
 x=torch.randn(1,137,32,dtype=dtype,requires_grad=True)
 lab=torch.randint(0,251,(137,))
 m=nn.Module()
 m.lm_head=nn.Linear(32,251,bias=False,dtype=dtype)
 n=copy.deepcopy(m)
 install_head(n)
 os.environ["GO2_LOGIT_CHUNK_ROWS"]="39"
 def run(net,part):
    a=x.detach().clone().requires_grad_(True)
    if part:
        with score_rows(lab,1.,lp,ent):
            v=net.lm_head(a)
    else:
        z=net.lm_head(a)
        v=torch.stack([lp(z,lab[None]),ent(z)],-1)
    loss=v[...,0].mean()-.01*v[...,1].mean()
    loss.backward()
    return v.detach(),loss.item(),torch.cat([a.grad.flatten(),net.lm_head.weight.grad.flatten()]).double()
 a,b=run(m,False),run(n,True)
 assert m.state_dict().keys()==n.state_dict().keys() and torch.equal(n.lm_head(x),m.lm_head(x))
 return dict(dtype=str(dtype),max_score=float((a[0]-b[0]).abs().max()),loss=[a[1],b[1]],grad_cos=torch.nn.functional.cosine_similarity(a[2],b[2],dim=0).item())
print(json.dumps([check(torch.float32),check(torch.bfloat16)]))
