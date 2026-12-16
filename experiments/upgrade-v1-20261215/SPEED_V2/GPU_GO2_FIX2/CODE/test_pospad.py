"""Reconstruct the historical 128 padding layouts using the literal branch used at runtime."""
import ast,json,os
from pathlib import Path
import torch
from torch.nn.utils.rnn import pad_sequence
from transformers.models.qwen3_5 import Qwen3_5TextConfig
from transformers.models.qwen3_5.modeling_qwen3_5 import Qwen3_5ForCausalLM
torch.set_num_threads(2)
torch.manual_seed(20261216)
def branch(path):
    tree=ast.parse(path.read_text())
    calls=[n.value for n in ast.walk(tree) if isinstance(n,ast.Assign)
           and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name)
           and n.value.func.id=='pad_sequence' and isinstance(n.value.args[0],ast.Name)
           and n.value.args[0].id=='transposed_response_position_ids']
    assert len(calls)==1
    expr=compile(ast.Expression(calls[0]),str(path),'eval')
    def reconstruct(rows):
        return eval(expr,{'pad_sequence':pad_sequence,
                         'transposed_response_position_ids':[r.t() for r in rows]}).transpose(1,2)
    return reconstruct
path=Path('work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py')
before=branch(Path(os.environ['f'])/path)
after=branch(path)
evidence=Path(os.environ['z'])/'data'
old_matched=new_matched=all_valid=generated=0
for name in ['A01','A23']:
    block=torch.load(evidence/(name+'.pt'),map_location='cpu',weights_only=True)
    keep=block['attention_mask'].bool()
    cut=keep.shape[1]-block['response_mask'].shape[1]
    positions=block['position_ids']
    assert len(keep)==64 and positions.ndim==3
    for start in [0,32]:
        rows=list(range(start,start+32))
        arrays=[]
        for i in rows:
            p=int(keep[i,:cut].sum())
            r=int(keep[i,cut:].sum())
            assert keep[i,:cut].tolist()==[False]*(cut-p)+[True]*p
            assert keep[i,cut:].tolist()==[True]*r+[False]*(keep.shape[1]-cut-r)
            assert torch.equal(positions[i,:,:cut][:,keep[i,:cut]],torch.arange(p).expand(3,-1))
            arrays.append(torch.arange(p,p+r).expand(3,-1))
            all_valid+=p+r
            generated+=int(block['response_mask'][i].sum())
        pold,pnew=[func(arrays) for func in [before,after]]
        pold=torch.nn.functional.pad(pold,(0,positions.shape[-1]-cut-pold.shape[-1]))
        assert torch.equal(pold,positions[rows,:,cut:]),'old reconstruction'
        for j,i in enumerate(rows):
            p=int(keep[i,:cut].sum())
            r=arrays[j].shape[-1]
            exp=torch.arange(p+r).expand(3,-1)
            prefix=positions[i,:,:cut][:,keep[i,:cut]]
            old_matched+=int(torch.equal(torch.cat([prefix,pold[j,:,:r]],dim=-1),exp))
            new_matched+=int(torch.equal(torch.cat([prefix,pnew[j,:,:r]],dim=-1),exp))
assert old_matched==4 and new_matched==128 and generated==614764
cfg=Qwen3_5TextConfig(vocab_size=101,hidden_size=64,intermediate_size=160,num_hidden_layers=2,
                      num_attention_heads=2,num_key_value_heads=2,head_dim=32,linear_conv_kernel_dim=4,
                      linear_key_head_dim=16,linear_value_head_dim=16,linear_num_key_heads=2,
                      linear_num_value_heads=2,layer_types=['linear_attention','full_attention'],
                      pad_token_id=None,attention_dropout=0.,use_cache=False)
model=Qwen3_5ForCausalLM(cfg).eval()
ids=torch.tensor([[31,48,29,8,25,21,33,72,89]])
pad_ids=torch.nn.functional.pad(ids,(0,7),value=0)
mask=pad_ids.ne(0).long()
prefix=torch.arange(4).expand(3,-1)
position_rows=[torch.arange(4,9).expand(3,-1),torch.arange(4,16).expand(3,-1)]
@torch.inference_mode()
def logits(tokens,attention,positions):
    return model(tokens,attention_mask=attention,position_ids=positions[:,None,:],use_cache=False).logits[:,:9]
ref=logits(ids,torch.ones_like(ids),torch.arange(9).expand(3,-1))
err=[]
for func in (before,after):
    mrope=torch.cat([prefix,func(position_rows)[0]],dim=-1)
    err.append(float((logits(pad_ids,mask,mrope)-ref).abs().max()))
assert err[0]>1e-6 and err[1]<=1e-6,(err,'fixture')
report=dict(rows=128,old_aligned=old_matched,patched_aligned=new_matched,
            valid_tokens=all_valid,generated_tokens=generated,fixture_model='Qwen3.5 tiny fp32, one linear and one full attention layer',
            fixture_old_max=err[0],fixture_patched_max=err[1])
Path('proof/CPU.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
