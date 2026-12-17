"""Numerically isolate packing equivalence from partial-mini renormalization."""
import torch,math,json,copy
from torch.nn.functional import cosine_similarity
torch.manual_seed(42)
net=torch.nn.Linear(8,1).double()
x=torch.randn(128,39,8,dtype=torch.double)
k=torch.randint(1,40,(128,))
mask=torch.arange(39)[None,:]<k[:,None]
adv=torch.randn_like(mask,dtype=torch.float64)
old=torch.randn_like(adv)*.1
ref=torch.randn_like(adv)*.2
def run(n,virtual,fixed):
 m=copy.deepcopy(net)
 den=8 if fixed else math.ceil(n/16)
 loss=0.
 for i in range(0,n,16):
  end=min(i+16,n)
  for j in range(i,end,1 if virtual else 16):
   s=slice(j,j+1 if virtual else end)
   z=m(x[s]).squeeze(-1)
   p=(z-old[s]).exp()
   clipped=torch.maximum(-adv[s]*p,-adv[s]*p.clamp(.8,1.2))
   pg=torch.where(adv[s]<0,torch.minimum(clipped,-adv[s]*3),clipped)
   d=ref[s]-z
   kl=(d.exp()-d-1).clamp(-10,10)
   v=((pg+.001*kl)*mask[s]).sum()/((mask[i:end].sum().double()+1e-8)*den)
   v.backward()
   loss+=v.item()
 return loss,torch.cat([p.grad.flatten() for p in m.parameters()])
def test(n):
 a,b,c=run(n,False,True),run(n,True,True),run(n,True,False)
 return dict(rows=n,groups=math.ceil(n/16),loss_official=a[0],loss_virtual=b[0],cosine=cosine_similarity(a[1],b[1],dim=0).item(),grad_diff_relative=((a[1]-b[1]).norm()/a[1].norm()).item(),rescale_if_actual_groups=(c[1].norm()/a[1].norm()).item())
print(json.dumps([test(n) for n in [32,58,66,67,128]],indent=1))
