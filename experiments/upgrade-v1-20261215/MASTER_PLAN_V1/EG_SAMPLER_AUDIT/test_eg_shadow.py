from types import SimpleNamespace
from pathlib import Path
import os, ast, torch
from eg_sampling_shadow import Shadow,observe,observe_logits
base=Path(os.environ['w'])/'cwsite/sglang/srt'
src=base/'sampling/penaltylib/presence_penalty.py'
spec=ast.parse(src.read_text())
fun=[x for x in ast.walk(spec) if isinstance(x,ast.FunctionDef) and x.name in ('_cumulate_output_tokens','_apply')]
ns=dict(torch=torch)
exec(compile(ast.Module(body=fun,type_ignores=[]),str(src),'exec'),ns)
@torch.no_grad()
def test(dtype):
 g=torch.Generator().manual_seed(227951)
 n=274
 ids=torch.randint(0,35,(n,),generator=g)
 ids[:5]=torch.tensor([9,9,9,4,4])
 ids[137:140]=torch.tensor([9,9,9])
 t=torch.zeros(n,dtype=torch.long)
 t[1:136]=1;t[137:140]=2;t[140:]=3
 logits=torch.randn(n,35,generator=g,dtype=dtype)
 backup=logits.clone()
 values=[]
 p=SimpleNamespace(cumulated_presence_penalties=torch.zeros(1,35),presence_penalties=torch.tensor([[1.1]]))
 for i in range(n):
  if not t[i]:continue
  if t[i]!=t[i-1]:p.cumulated_presence_penalties.zero_()
  v=logits[i].float().clone().unsqueeze(0)
  ns['_apply'](p,v)
  values.append(v.log_softmax(-1)[0,ids[i]])
  ns['_cumulate_output_tokens'](p,ids[i:i+1])
 expected=torch.stack(values)
 for block in (1,17,64,128,4096):
  state=Shadow(t,ids)
  for j in range(0,n,block):state.update(logits[None,j:j+block],ids[None,j:j+block])
  assert torch.equal(state.finish(),expected)
 # Simulate left prompt padding, tools, right padding and the shift by one.
 m={'input_ids':torch.cat([torch.zeros(3,dtype=torch.long),ids,torch.zeros(7,dtype=torch.long)])[None],
    'attention_mask':torch.cat([torch.zeros(3),torch.ones(n),torch.zeros(7)])[None],
    'eg_check_turn':torch.cat([t[1:],torch.zeros(7,dtype=torch.long)])[None]}
 bag=[]
 with torch.no_grad(),observe(m,bag):
  observe_logits(logits.roll(-1,0)[None],ids.roll(-1,0)[None])
 assert torch.equal(bag[0][m['eg_check_turn']>0],expected)
 assert torch.equal(logits,backup)
 print(dtype,'matched',len(expected),'five chunk sizes + padding verified')
for dtype in [torch.float32,torch.bfloat16]:test(dtype)
