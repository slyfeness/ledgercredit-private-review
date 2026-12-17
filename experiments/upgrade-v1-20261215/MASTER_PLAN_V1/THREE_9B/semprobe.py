"""CPU counterexamples with the installed functions. Does not load model weights."""
import ast,torch,os,json,hashlib
from pathlib import Path
from types import SimpleNamespace as Box
sg=Path(os.environ['w'])/'cwsite/sglang/srt'
v=Path('work/CW-GRPO/verl')
hashes={}
def fn(path,symbol,owner=None):
    hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    tree=ast.parse(path.read_text())
    if owner:tree=next(f for f in tree.body if getattr(f,'name','')==owner)
    node=next(f for f in tree.body if getattr(f,'name','')==symbol)
    exec(compile('from __future__ import annotations\n'+ast.unparse(node),str(path),'exec'),globals())
    return globals()[symbol]
orch=sg/'sampling/penaltylib/orchestrator.py'
pen=orch.parent/'presence_penalty.py'
class O:pass
class P:pass
for k in ['apply','accumulate_additive_penalties','accumulate_scaling_penalties']:
    setattr(O,k,fn(orch,k,'BatchedPenalizerOrchestrator'))
for k in ['_prepare','_cumulate_output_tokens','_apply']:
    setattr(P,k,fn(pen,k,'BatchedPresencePenalizer'))
P.apply=P._apply
o=O();p=P();o.penalizers={0:p};p.is_multiplicative=False;p._is_prepared=True
p.orchestrator=Box(reqs=lambda:[Box(sampling_params=Box(presence_penalty=1.1))],vocab_size=32,device='cpu')
p._prepare()
# The first accepted draft token has index 0, never seen before.
raw=torch.full((1,32),-50.);raw[0,:2]=0
spec=raw.repeat(3,1);o.apply(spec,repeat=3)
normal=raw.clone();p._cumulate_output_tokens(torch.tensor([0]));o.apply(normal)
def p0(logits):
    values,inds=torch.topk(logits,20)
    q=values.softmax(-1)
    q[q.cumsum(0)-q>=.95]=0.
    return float(q[inds==0]/q.sum())
prob=dict(native=p0(normal[0]),verify=p0(spec[1]),logit_delta=float(spec[1,0]-normal[0,0]))
masked_mean=fn(v/'utils/torch_functional.py','masked_mean')
masked_sum=fn(v/'utils/torch_functional.py','masked_sum')
verl_F=Box(masked_mean=masked_mean)
agg=fn(v/'trainer/ppo/core_algos.py','agg_loss')
mask=torch.tensor([[1.,0.,0.],[1.,1.,1.]],dtype=torch.float64)
theta=torch.tensor([1.,2.],dtype=torch.float64,requires_grad=True)
loss=theta[:,None].expand_as(mask)
def batch(n):
    x=sum(agg(a,b,'token-mean') for a,b in zip(loss.split(n),mask.split(n)))/(2//n)
    return dict(loss=float(x.detach()),gradient=torch.autograd.grad(x,theta)[0].tolist())
data=dict(presence=prob,micro1=batch(1),micro2=batch(2),hashes=hashes)
print(prob,data['micro1'],data['micro2'])
(Path(os.environ['OUT'])/'CPU_SEMANTICS.json').write_text(json.dumps(data,indent=1)+'\n')
